; ===========================================================================
;  Instalador de Barbería Joel - Sistema de registro contable simplificado
;  Generado con Inno Setup 6.7.4 (https://jrsoftware.org/isinfo.php)
;  Compilar con:  ISCC.exe instalador.iss
; ===========================================================================

#define MiAppNombre "Barbería Joel - Sistema de registro contable"
#define MiVersion "1.0.0"

[Setup]
AppId={{B7A9F3C2-6D4E-4F1A-9C3B-2E8D5A7F1B6C}
AppName={#MiAppNombre}
AppVersion={#MiVersion}
AppVerName={#MiAppNombre} {#MiVersion}
AppPublisher=Barbería Joel
AppPublisherURL=https://jrsoftware.org/isinfo.php
DefaultDirName={autopf}\BarberiaJoel
DefaultGroupName=Barbería Joel
AllowNoIcons=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputDir=salida
OutputBaseFilename=Instalador_BarberiaJoel_{#MiVersion}
SetupIconFile=..\recursos\barberia.ico
UninstallDisplayIcon={app}\BarberiaJoel.exe
UninstallDisplayName={#MiAppNombre}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
DisableProgramGroupPage=yes
CloseApplications=yes
VersionInfoVersion=1.0.0.0
VersionInfoCompany=Barbería Joel
VersionInfoDescription=Instalador del sistema de registro contable para Barbería Joel
VersionInfoProductName=Barbería Joel
VersionInfoProductVersion=1.0.0

InfoBeforeFile=antes_de_instalar.txt

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "desktopicon"; Description: "Crear un acceso directo en el escritorio"; GroupDescription: "Accesos directos:"

[Files]
Source: "dist\BarberiaJoel.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "dist\ConfigurarBarberia.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "dist\PrepararBase.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\schema.sql"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\config.example.json"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\recursos\barberia.ico"; DestDir: "{app}\recursos"; Flags: ignoreversion

[Icons]
Name: "{group}\Barbería Joel"; Filename: "{app}\BarberiaJoel.exe"; Comment: "Abrir el sistema de registro contable"
Name: "{group}\Configurar conexión a PostgreSQL"; Filename: "{app}\ConfigurarBarberia.exe"; Comment: "Asistente para configurar la conexión y preparar la base de datos"
Name: "{group}\Preparar base de datos (avanzado)"; Filename: "{app}\PrepararBase.exe"; Parameters: "--pausa"; Comment: "Crear la base de datos y las tablas con la configuración actual"
Name: "{group}\Leer manual de usuario (README)"; Filename: "{app}\README.md"; Comment: "Abrir el manual de uso e instalación"
Name: "{group}\Desinstalar Barbería Joel"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Barbería Joel"; Filename: "{app}\BarberiaJoel.exe"; Tasks: desktopicon; Comment: "Abrir el sistema de registro contable"

[Run]
Filename: "{app}\ConfigurarBarberia.exe"; Description: "Abrir el asistente para configurar la conexión a PostgreSQL"; Flags: nowait postinstall; Check: NoEsSilencioso
Filename: "{app}\BarberiaJoel.exe"; Description: "Abrir Barbería Joel ahora"; Flags: nowait postinstall unchecked; Check: NoEsSilencioso

[Code]
function NoEsSilencioso(): Boolean;
begin
  Result := not WizardSilent;
end;
