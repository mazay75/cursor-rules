#requires -Version 5.1
<#
 Регистрирует задачу планировщика Windows: каждый час запуск автопуша двух repo.
 От имени текущего пользователя (interactive) — нужны сохранённые учётные данные GitHub HTTPS.
 Чтобы удалить: .\Unregister-AutoPushScheduledTask.ps1
#>
$TaskName = 'CURSOR-auto-push-canonical-repos'
$Script   = Join-Path $PSScriptRoot 'auto-push-canonical-repos.ps1'

if (-not (Test-Path -LiteralPath $Script)) {
    throw "Не найден скрипт: $Script"
}

$ps = Join-Path $env:WINDIR 'System32\WindowsPowerShell\v1.0\powershell.exe'
if (-not (Test-Path -LiteralPath $ps)) { throw "Не найден powershell: $ps" }

$arg = '-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "{0}"' -f $Script

Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue

$action = New-ScheduledTaskAction -Execute $ps -Argument $arg
# Старт через ~2 мин, далее — каждый час (до 365 суток назначения задачи при необходимости переподключить)
$t0 = (Get-Date).AddMinutes(2)
$trigger = New-ScheduledTaskTrigger -Once -At $t0 -RepetitionInterval (New-TimeSpan -Hours 1) `
    -RepetitionDuration (New-TimeSpan -Days 365)
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Principal $principal -Description 'Auto git commit + push: E:\CURSOR\SKILLS, E:\CURSOR\IO_ASSISTANT_SKILLS' | Out-Null

Write-Host "Задача зарегистрирована: $TaskName (каждый час)."
Write-Host "Лог: E:\CURSOR\tmp\auto-push-canonical-repos.log"
