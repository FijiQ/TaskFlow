# Запусти этот скрипт один раз чтобы создать ярлык на рабочем столе
# В PowerShell: .\create_shortcut.ps1

$ProjectPath = Split-Path -Parent $MyInvocation.MyCommand.Path
$BatchFile = Join-Path $ProjectPath "run.bat"
$DesktopPath = [Environment]::GetFolderPath("Desktop")
$ShortcutPath = Join-Path $DesktopPath "TaskFlow.lnk"

$Shell = New-Object -ComObject WScript.Shell
$Shortcut = $Shell.CreateShortcut($ShortcutPath)
$Shortcut.TargetPath = $BatchFile
$Shortcut.WorkingDirectory = $ProjectPath
$Shortcut.Description = "TaskFlow — менеджер задач"
$Shortcut.WindowStyle = 7  # свёрнутое окно консоли (консоль не мелькает)
$Shortcut.Save()

Write-Host "✅ Ярлык TaskFlow создан на рабочем столе!" -ForegroundColor Green
