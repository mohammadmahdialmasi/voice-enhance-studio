param(
  [switch]$SkipInstaller,
  [Parameter(Mandatory = $true)]
  [string]$ArtifactSuffix
)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root

function Invoke-CheckedCommand {
  param(
    [string]$Command,
    [string[]]$CommandArgs
  )

  & $Command @CommandArgs
  if ($LASTEXITCODE -ne 0) {
    throw "$Command failed with exit code $LASTEXITCODE"
  }
}

if ($ArtifactSuffix -notmatch '^[A-Za-z0-9-]+$') {
  throw "ArtifactSuffix may contain only letters, numbers, and hyphens."
}

New-Item -ItemType Directory -Force -Path "release\output" | Out-Null
$artifactTag = "-$ArtifactSuffix"
$portableName = "VoiceEnhanceStudio-1.0.0-Windows-x64$artifactTag-Portable.exe"
$installerName = "VoiceEnhanceStudio-1.0.0-Windows-x64$artifactTag-Setup.exe"
$artifactPaths = @(
  (Join-Path "release\output" $portableName),
  (Join-Path "release\output" $installerName)
)
$existingArtifacts = $artifactPaths | Where-Object { Test-Path $_ }
if ($existingArtifacts) {
  throw "Refusing to overwrite existing release artifact(s): $($existingArtifacts -join ', ')"
}

$venv = ".build-venv$artifactTag"
$workPath = "build\pyinstaller$artifactTag"
$distPath = "release\windows-onedir$artifactTag"
foreach ($path in @($venv, $workPath, $distPath)) {
  if (Test-Path $path) {
    throw "Refusing to reuse an existing build environment or output: $path"
  }
}

Invoke-CheckedCommand "npm" @("ci")
Invoke-CheckedCommand "npm" @("run", "build")
Invoke-CheckedCommand "python" @("-m", "pytest")

$launcher = Get-Command py -ErrorAction Stop
Invoke-CheckedCommand $launcher.Source @("-3.13", "-m", "venv", $venv)
$python = Join-Path $venv "Scripts\python.exe"
Invoke-CheckedCommand $python @("-m", "pip", "install", "--disable-pip-version-check", "--upgrade", "pip")
Invoke-CheckedCommand $python @("-m", "pip", "install", "--disable-pip-version-check", ".[build]")

$buildAudit = & $python "-c", "import importlib.util; forbidden=['pytest','_pytest','pygments','hypothesis','IPython','jedi','mypy']; missing=[name for name in forbidden if importlib.util.find_spec(name) is not None]; assert not missing, 'Developer/test package leaked into build environment: ' + ', '.join(missing)"
if ($LASTEXITCODE -ne 0) {
  throw "The isolated build environment contains a forbidden developer/test package."
}

# NumPy exposes an optional test runner through an import in __init__.py.
# Remove only that developer-only hook; the application uses NumPy runtime APIs.
$numpyTestHookPatch = & $python "-c", "import numpy, pathlib; root=pathlib.Path(numpy.__file__).parent; blocks=['    # Pytest testing\n    from numpy._pytesttester import PytestTester\n    test = PytestTester(__name__)\n    del PytestTester\n','from numpy._pytesttester import PytestTester\n\ntest = PytestTester(__name__)\ndel PytestTester\n']; [(lambda p: p.write_text(p.read_text(encoding='utf-8').replace(block, ''), encoding='utf-8'))(p) for p in root.rglob('*.py') for block in blocks if block in p.read_text(encoding='utf-8')]; (root/'_pytesttester.py').unlink(missing_ok=True)"
if ($LASTEXITCODE -ne 0) {
  throw "Could not remove NumPy's developer-only test hook from the build environment."
}

Invoke-CheckedCommand $python @(
  "-m", "PyInstaller", "build_windows.spec", "--clean", "--noconfirm",
  "--distpath", $distPath, "--workpath", $workPath
)
[System.IO.File]::Copy(
  (Join-Path $distPath "VoiceEnhanceStudio.exe"),
  (Join-Path "release\output" $portableName),
  $false
)

$archiveViewer = Join-Path $venv "Scripts\pyi-archive_viewer.exe"
if (-not (Test-Path $archiveViewer)) {
  $archiveViewer = Join-Path $venv "Scripts\pyi-archive-viewer.exe"
}
if (-not (Test-Path $archiveViewer)) {
  throw "PyInstaller archive viewer was not found in the isolated build environment."
}
$portablePath = Join-Path "release\output" $portableName
$archiveAudit = (& $archiveViewer -r -b $portablePath 2>&1 | Out-String)
$forbiddenArchivePatterns = @(
  "(?i)(^|[.\x5c/])_pytest([.\x5c/]|$)",
  "(?i)(^|[.\x5c/])pygments([.\x5c/]|$)",
  "(?i)^numpy([.\x5c/].*)?(_pytesttester|\\.tests)([.\x5c/]|$)",
  "(?i)(_multiarray_tests|pydantic\.mypy|pydantic\.v1\.mypy|pydantic\.v1\._hypothesis_plugin|dotenv\.ipython)",
  "(?i)(^|[.\x5c/])(pytest|hypothesis|IPython|jedi|mypy)([.\x5c/]|$)"
)
$archiveLeaks = foreach ($pattern in $forbiddenArchivePatterns) {
  $matches = [regex]::Matches($archiveAudit, $pattern)
  foreach ($match in $matches) { $match.Value }
}
if ($archiveLeaks.Count -gt 0) {
  throw "Developer/test modules remain in the frozen archive: $($archiveLeaks | Select-Object -Unique -Join ', ')"
}

if (-not $SkipInstaller) {
  $iscc = @(
    "$env:ProgramFiles(x86)\Inno Setup 6\ISCC.exe",
    "$env:ProgramFiles\Inno Setup 6\ISCC.exe",
    "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe"
  ) | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
  if ($iscc) {
    $installerBuildPath = "..\..\$distPath"
    Invoke-CheckedCommand $iscc @(
      "/DArtifactSuffix=$artifactTag",
      "/DBuildDir=$installerBuildPath",
      "build\windows\installer.iss"
    )
  } else {
    throw "Install Inno Setup 6 to build the installer. Use -SkipInstaller only when intentionally omitting it."
  }
}
