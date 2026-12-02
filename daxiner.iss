; Daxîner — sazkerê Windowsê (Inno Setup 6). Bername û pêveka Chrome bi hev re saz dike.
#define AppVer GetEnv("DAXINER_VER")
#if AppVer == ""
  #define AppVer "1.2"
#endif

[Setup]
AppId={{6F1B6C1E-4C7B-4E0E-9B7A-DA51E2A0D0A1}
AppName=Daxîner
AppVersion={#AppVer}
AppPublisher=Ahmet Acar
DefaultDirName={localappdata}\Programs\Daxiner
DefaultGroupName=Daxîner
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=dist
OutputBaseFilename=Daxiner-Setup
SetupIconFile=Daxiner.ico
UninstallDisplayIcon={app}\Daxiner.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes

[Languages]
Name: "tr"; MessagesFile: "compiler:Languages\Turkish.isl"
Name: "en"; MessagesFile: "compiler:Default.isl"

[CustomMessages]
tr.Desk=Masaüstüne simge koy / Sermasê îkon deyne
en.Desk=Desktop icon / Sermasê îkon deyne
tr.Auto=Windows ile başlat / Bi Windowsê re dest pê bike
en.Auto=Start with Windows / Bi Windowsê re dest pê bike
tr.Ext=Chrome eklentisini kur / Pêveka Chrome saz bike
en.Ext=Install the Chrome extension / Pêveka Chrome saz bike
tr.Open=Daxîner'i aç / Daxînerê veke
en.Open=Open Daxîner / Daxînerê veke

[Tasks]
Name: "desktop"; Description: "{cm:Desk}"
Name: "auto"; Description: "{cm:Auto}"

[Files]
Source: "dist\Daxiner.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "peveka-chrome\*"; DestDir: "{app}\peveka-chrome"; Flags: ignoreversion recursesubdirs

[Icons]
Name: "{group}\Daxîner"; Filename: "{app}\Daxiner.exe"
Name: "{group}\Daxîner — Chrome"; Filename: "{app}\Daxiner.exe"; Parameters: "--peveka"
Name: "{userdesktop}\Daxîner"; Filename: "{app}\Daxiner.exe"; Tasks: desktop

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "Daxiner"; ValueData: """{app}\Daxiner.exe"" --veşartî"; Tasks: auto; Flags: uninsdeletevalue

[Run]
Filename: "{app}\Daxiner.exe"; Parameters: "--peveka"; Description: "{cm:Ext}"; Flags: nowait postinstall skipifsilent
Filename: "{app}\Daxiner.exe"; Description: "{cm:Open}"; Flags: nowait postinstall skipifsilent unchecked

[UninstallRun]
Filename: "{cmd}"; Parameters: "/C taskkill /IM Daxiner.exe /F"; Flags: runhidden; RunOnceId: "KillDaxiner"
