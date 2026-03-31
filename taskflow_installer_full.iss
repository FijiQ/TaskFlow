[Setup]
AppName=TaskFlow
AppVersion=1.1
AppVerName=TaskFlow 1.1
AppPublisher=TaskFlow
AppPublisherURL=https://github.com/taskflow
AppSupportURL=https://github.com/taskflow
AppUpdatesURL=https://github.com/taskflow
DefaultDirName={autopf}\TaskFlow
DefaultGroupName=TaskFlow
AllowNoIcons=yes
LicenseFile=C:\Users\fijiq\Desktop\Project_1\LICENSE.txt
InfoBeforeFile=C:\Users\fijiq\Desktop\Project_1\BEFORE_INSTALL.txt
InfoAfterFile=C:\Users\fijiq\Desktop\Project_1\AFTER_INSTALL.txt
OutputDir=C:\Users\fijiq\Desktop\Project_1\installer
OutputBaseFilename=TaskFlow_Setup_v1.0
SetupIconFile=C:\Users\fijiq\Desktop\Project_1\taskflow_1.ico
WizardImageFile=C:\Users\fijiq\Desktop\Project_1\wizard_image.bmp
WizardSmallImageFile=C:\Users\fijiq\Desktop\Project_1\wizard_banner.bmp
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\TaskFlow.exe
UninstallDisplayName=TaskFlow
PrivilegesRequired=admin
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"

[Tasks]
Name: "desktopicon"; Description: "Создать ярлык на рабочем столе"; GroupDescription: "Дополнительные параметры:"
Name: "startupicon"; Description: "Запускать TaskFlow при старте Windows"; GroupDescription: "Дополнительные параметры:"
Name: "quicklaunch"; Description: "Закрепить на панели задач"; GroupDescription: "Дополнительные параметры:"

[Files]
Source: "C:\Users\fijiq\Desktop\Project_1\dist\TaskFlow.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "C:\Users\fijiq\Desktop\Project_1\taskflow_1.ico"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\TaskFlow"; Filename: "{app}\TaskFlow.exe"; IconFilename: "{app}\taskflow_1.ico"; Comment: "Менеджер задач TaskFlow"
Name: "{group}\Удалить TaskFlow"; Filename: "{uninstallexe}"; IconFilename: "{app}\taskflow_1.ico"
Name: "{autodesktop}\TaskFlow"; Filename: "{app}\TaskFlow.exe"; IconFilename: "{app}\taskflow_1.ico"; Tasks: desktopicon; Comment: "Менеджер задач TaskFlow"
Name: "{userstartup}\TaskFlow"; Filename: "{app}\TaskFlow.exe"; Tasks: startupicon

[Run]
Filename: "{app}\TaskFlow.exe"; Description: "Запустить TaskFlow после установки"; Flags: nowait postinstall skipifsilent

[UninstallRun]
Filename: "taskkill"; Parameters: "/f /im TaskFlow.exe"; Flags: runhidden

[Messages]
WelcomeLabel1=Добро пожаловать в установщик TaskFlow
WelcomeLabel2=Сейчас будет установлено приложение TaskFlow — менеджер задач.%n%nРекомендуется закрыть все другие приложения перед продолжением установки.%n%nНажмите Далее для продолжения.
FinishedHeadingLabel=Установка TaskFlow завершена!
FinishedLabel=TaskFlow успешно установлен на ваш компьютер.%n%nЗапустите приложение через ярлык на рабочем столе.
