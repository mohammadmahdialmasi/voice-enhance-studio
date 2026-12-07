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

$launcher = Get-Command py -ErrorAction Stop
Invoke-CheckedCommand $launcher.Source @("-3.13", "-m", "venv", $venv)
$python = Join-Path $venv "Scripts\python.exe"
Invoke-CheckedCommand $python @("-m", "pip", "install", "--disable-pip-version-check", "--upgrade", "pip")
Invoke-CheckedCommand $python @("-m", "pip", "install", "--disable-pip-version-check", ".[build,test]")
Invoke-CheckedCommand $python @("-m", "pytest")
Invoke-CheckedCommand $python @(
  "-m", "PyInstaller", "build_windows.spec", "--clean", "--noconfirm",
  "--distpath", $distPath, "--workpath", $workPath
)
[System.IO.File]::Copy(
  (Join-Path $distPath "VoiceEnhanceStudio.exe"),
  (Join-Path "release\output" $portableName),
  $false
)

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
