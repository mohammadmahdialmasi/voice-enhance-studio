; Voice Enhance Studio per-user installer
#define AppName "Voice Enhance Studio"
#define AppExe "VoiceEnhanceStudio.exe"
#ifndef ArtifactSuffix
  #define ArtifactSuffix ""
#endif
#ifndef BuildDir
  #define BuildDir "..\..\release\windows-onedir"
#endif

[Setup]
AppId={{B0B6E3D9-3C8D-4A2D-AF71-6DFA1A1E6CF7}
AppName={#AppName}
AppVersion=1.0.0
DefaultDirName={localappdata}\Programs\{#AppName}
DisableDirPage=no
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=..\..\release\output
OutputBaseFilename=VoiceEnhanceStudio-1.0.0-Windows-x64{#ArtifactSuffix}-Setup
Compression=lzma2
SolidCompression=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

[Files]
Source: "{#BuildDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"
