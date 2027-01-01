; Daxîner — sazkerê Windowsê (Inno Setup 6). Bername û pêveka Chrome, Edge û Firefoxê bi hev re saz dike.
; guhertoya ku tê dîtin (wek di guherto.py de) û jimareya avakirinê (tenê di taybetiyên pelî de)
#define AppVer "1.2"
#define BuildVer GetEnv("DAXINER_VER")
#if BuildVer == ""
  #define BuildVer "1.2.0"
#endif

[Setup]
AppId={{6F1B6C1E-4C7B-4E0E-9B7A-DA51E2A0D0A1}
AppName=Daxînera Mamoste {#AppVer}
AppVerName=Daxînera Mamoste {#AppVer}
AppVersion={#AppVer}
VersionInfoVersion={#BuildVer}
AppPublisher=Osman ASLANOĞLU
AppPublisherURL=https://www.osmanaslanoglu.com/
DefaultDirName={localappdata}\Programs\Daxiner
DefaultGroupName=Daxînera Mamoste
DisableProgramGroupPage=yes
UsePreviousGroup=no
PrivilegesRequired=lowest
OutputDir=dist
OutputBaseFilename=Daxiner-Setup
SetupIconFile=Daxiner.ico
WizardImageFile=saz-mezin.bmp
WizardSmallImageFile=saz-bicuk.bmp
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
tr.Ext=Tarayıcı eklentisini kur (Chrome, Edge, Firefox) / Pêveka gerokê saz bike
en.Ext=Install the browser extension (Chrome, Edge, Firefox) / Pêveka gerokê saz bike
tr.Open=Daxînera Mamoste 1.2'yi aç / Daxînera Mamoste 1.2 veke
en.Open=Open Daxînera Mamoste 1.2 / Daxînera Mamoste 1.2 veke

[Tasks]
Name: "desktop"; Description: "{cm:Desk}"
Name: "auto"; Description: "{cm:Auto}"

[Files]
Source: "dist\Daxiner.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "peveka-chrome\*"; DestDir: "{app}\peveka-chrome"; Flags: ignoreversion recursesubdirs
Source: "peveka-firefox\*"; DestDir: "{app}\peveka-firefox"; Flags: ignoreversion recursesubdirs

[InstallDelete]
; kurteriyên bi navê kevn (heta 1.2.7 "Daxîner")
Type: files; Name: "{userprograms}\Daxîner\Daxîner.lnk"
Type: files; Name: "{userprograms}\Daxîner\Daxîner — Chrome.lnk"
Type: files; Name: "{userprograms}\Daxînera Mamoste\Daxînera Mamoste — Chrome.lnk"
Type: files; Name: "{userprograms}\Daxînera Mamoste\Daxînera Mamoste.lnk"
Type: files; Name: "{userprograms}\Daxînera Mamoste\Daxînera Mamoste — Pêveka gerokê.lnk"
Type: files; Name: "{userdesktop}\Daxînera Mamoste.lnk"
Type: dirifempty; Name: "{userprograms}\Daxîner"
Type: files; Name: "{userdesktop}\Daxîner.lnk"

[Icons]
Name: "{group}\Daxînera Mamoste {#AppVer}"; Filename: "{app}\Daxiner.exe"
Name: "{group}\Daxînera Mamoste {#AppVer} — Pêveka gerokê"; Filename: "{app}\Daxiner.exe"; Parameters: "--peveka"
Name: "{userdesktop}\Daxînera Mamoste {#AppVer}"; Filename: "{app}\Daxiner.exe"; Tasks: desktop

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "Daxiner"; ValueData: """{app}\Daxiner.exe"" --veşartî"; Tasks: auto; Flags: uninsdeletevalue

[Run]
Filename: "{app}\Daxiner.exe"; Parameters: "--peveka"; Description: "{cm:Ext}"; Flags: nowait postinstall skipifsilent
Filename: "{app}\Daxiner.exe"; Description: "{cm:Open}"; Flags: nowait postinstall skipifsilent unchecked

[UninstallRun]
Filename: "{cmd}"; Parameters: "/C taskkill /IM Daxiner.exe /F"; Flags: runhidden; RunOnceId: "KillDaxiner"

[Code]
{ Daxînera vekirî pelê .exe digire: berî kopîkirinê wê bigire. Daxistin ji cihê xwe didomin. }
function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  R: Integer;
begin
  Exec(ExpandConstant('{cmd}'), '/C taskkill /IM Daxiner.exe /T /F', '', SW_HIDE, ewWaitUntilTerminated, R);
  Sleep(800);
  Result := '';
end;
