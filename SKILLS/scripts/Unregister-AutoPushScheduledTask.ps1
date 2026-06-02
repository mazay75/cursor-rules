#requires -Version 5.1
Unregister-ScheduledTask -TaskName 'CURSOR-auto-push-canonical-repos' -Confirm:$false -ErrorAction SilentlyContinue
Write-Host 'Задача CURSOR-auto-push-canonical-repos удалена (если была).'
