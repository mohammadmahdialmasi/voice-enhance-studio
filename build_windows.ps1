param(
  [switch]$SkipInstaller,
  [string]$ArtifactSuffix = ""
)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root

if ($ArtifactSuffix -and $ArtifactSuffix -notmatch '^[A-Za-z0-9-]+$') {
  throw "ArtifactSuffix may contain only letters, numbers, and hyphens."
}

New-Item -ItemType Directory -Force -Path "release\output" | Out-Null
npm ci
npm run build
python -m pip install -e ".[build,test]"
python -m PyInstaller build_windows.spec --clean --noconfirm --distpath "release\windows-onedir"

$artifactTag = if ($ArtifactSuffix) { "-$ArtifactSuffix" } else { "" }
$portableName = "VoiceEnhanceStudio-1.0.0-Windows-x64$artifactTag-Portable.exe"
Copy-Item "release\windows-onedir\VoiceEnhanceStudio.exe" "release\output\$portableName" -Force

if (-not $SkipInstaller) {
  $iscc = @(
    "$env:ProgramFiles(x86)\Inno Setup 6\ISCC.exe",
    "$env:ProgramFiles\Inno Setup 6\ISCC.exe",
    "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe"
  ) | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
  if (-not $iscc) {
    $winget = Get-Command winget -ErrorAction SilentlyContinue
    if ($winget) {
      winget install --id JRSoftware.InnoSetup --exact --silent --accept-package-agreements --accept-source-agreements
      $iscc = @(
        "$env:ProgramFiles(x86)\Inno Setup 6\ISCC.exe",
        "$env:ProgramFiles\Inno Setup 6\ISCC.exe",
        "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe"
      ) | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
    }
  }
  if ($iscc) {
    & $iscc "/DArtifactSuffix=$artifactTag" "build\windows\installer.iss"
  } else {
    Write-Warning "Inno Setup is unavailable; portable artifact was built, but the installer was not."
  }
}
