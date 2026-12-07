; =====================================================================
; Family-Safe Cutter - Windows setup (Inno Setup 6)
; =====================================================================
;
; Makes FamilySafeCutter-Setup-x64.exe from the PyInstaller folder
; dist\FamilySafeCutter (see .github/workflows/build.yml).
;
; Build (from the repository folder, after PyInstaller):
;   ISCC.exe /DAppVersion=3.1 installer\FamilySafeCutter.iss
;
; The version is NOT written here. The workflow reads APP_VERSION
; from FamilySafeCutter.py and gives it with /DAppVersion=...
;
; The setup:
;   - installs to C:\Program Files\Family-Safe Cutter (all users),
;   - makes a Start menu shortcut (desktop shortcut optional),
;   - adds "Family-Safe Cutter" to Settings > Apps with an uninstaller.
; The uninstaller removes only the files that the setup installed.
; The videos, the .fscuts.json files and the .family_safe_* folders
; next to the videos are not touched.
;
; See brain/04-Decisions/ADR-019-Inno-Setup-Installer.md
; =====================================================================

#ifndef AppVersion
  #error Give the version: ISCC /DAppVersion=x.y installer\FamilySafeCutter.iss
#endif

#define AppName      "Family-Safe Cutter"
#define AppExeName   "FamilySafeCutter.exe"
#define AppPublisher "sotbom"
#define AppURL       "https://github.com/sotbom/Family-Safe-Cutter"

[Setup]
; Fixed ID of this program for Windows. NEVER change it.
; The same AppId makes a new setup upgrade the installed version
; (no second entry in Settings > Apps).
AppId={{3D9388A9-F64B-481D-8CB7-A51E4C9FF0B4}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher={#AppPublisher}
AppPublisherURL={#AppURL}
AppSupportURL={#AppURL}/issues
AppUpdatesURL={#AppURL}/releases
VersionInfoVersion={#AppVersion}
VersionInfoProductName={#AppName}
VersionInfoDescription={#AppName} Setup

; Install for all users in Program Files (needs the admin "Yes").
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
PrivilegesRequired=admin

; 64-bit program, Windows 10 or later.
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0

; Pages: MIT license (accept), then the third-party notices (GPL).
LicenseFile=..\LICENSE
InfoBeforeFile=..\THIRD-PARTY-NOTICES.txt

; Icon of the setup and of the entry in Settings > Apps.
SetupIconFile=..\icon.ico
UninstallDisplayIcon={app}\{#AppExeName}
UninstallDisplayName={#AppName}

; Close a running Family-Safe Cutter before upgrade or uninstall.
CloseApplications=yes
RestartApplications=no

WizardStyle=modern
Compression=lzma2/max
SolidCompression=yes

OutputDir=..\dist
OutputBaseFilename=FamilySafeCutter-Setup-x64

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
; The full PyInstaller folder: the exe, _internal (Python, Tk,
; assets\ffmpeg.exe, ffprobe.exe, mpv.exe, icon.ico) and the
; license files (LICENSE.txt, THIRD-PARTY-NOTICES.txt, licenses\).
Source: "..\dist\FamilySafeCutter\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\{#AppExeName}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(AppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent
