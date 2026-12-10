#ifndef AppVersion
  #define AppVersion "0.15.7"
#endif

[Setup]
AppId={{B51CF838-BA38-4D7F-87D0-ECF101A51936}
AppName=SocialClip Sogix
AppVersion={#AppVersion}
AppPublisher=SOGIX Tecnologia
DefaultDirName={localappdata}\Programs\SocialClip
DefaultGroupName=SocialClip Sogix
PrivilegesRequired=lowest
UsePreviousAppDir=yes
DisableProgramGroupPage=yes
CloseApplications=yes
RestartApplications=no
UninstallDisplayIcon={app}\SocialClip.exe
SetupIconFile=..\assets\icon.ico
OutputDir=..\dist
OutputBaseFilename=SocialClip-Sogix-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible

[Files]
Source: "..\dist\SocialClip-Sogix-Windows.exe"; DestDir: "{app}"; DestName: "SocialClip.exe"; Flags: ignoreversion
Source: "..\dist\SocialClip-Sogix-CLI.exe"; DestDir: "{app}"; DestName: "SocialClip-CLI.exe"; Flags: ignoreversion

[Icons]
Name: "{group}\SocialClip Sogix"; Filename: "{app}\SocialClip.exe"; WorkingDir: "{app}"
Name: "{autodesktop}\SocialClip Downloader"; Filename: "{app}\SocialClip.exe"; WorkingDir: "{app}"

[Run]
Filename: "{app}\SocialClip.exe"; Description: "Abrir SocialClip Sogix"; Flags: nowait postinstall skipifsilent

[Code]
var
  BackedUpPrevious: Boolean;
  InstallCompleted: Boolean;
  HealthExitCode: Integer;

procedure CurStepChanged(CurStep: TSetupStep);
var
  CurrentExe: String;
  BackupExe: String;
begin
  if CurStep = ssInstall then
  begin
    CurrentExe := ExpandConstant('{app}\SocialClip.exe');
    BackupExe := ExpandConstant('{app}\SocialClip.previous.exe');
    BackedUpPrevious := False;
    if FileExists(CurrentExe) then
    begin
      if not FileCopy(CurrentExe, BackupExe, False) then
        RaiseException('Nao foi possivel preservar o executavel anterior. Instalacao interrompida.');
      BackedUpPrevious := True;
    end;
  end;
  if CurStep = ssPostInstall then
  begin
    if not FileExists(ExpandConstant('{app}\SocialClip.exe')) then
      RaiseException('Executavel ausente apos a instalacao.');
    if not Exec(ExpandConstant('{app}\SocialClip-CLI.exe'), '--help',
                ExpandConstant('{app}'), SW_HIDE, ewWaitUntilTerminated,
                HealthExitCode) or (HealthExitCode <> 0) then
      RaiseException('Validacao do executavel falhou. Restaurando versao anterior.');
    InstallCompleted := True;
  end;
end;

procedure DeinitializeSetup();
begin
  if BackedUpPrevious and not InstallCompleted then
    FileCopy(ExpandConstant('{app}\SocialClip.previous.exe'),
             ExpandConstant('{app}\SocialClip.exe'), False);
end;
