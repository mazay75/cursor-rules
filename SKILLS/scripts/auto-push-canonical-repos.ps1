#requires -Version 5.1
param(
    [switch] $DryRun
)

$ErrorActionPreference = 'Continue'

$Repos = @(
    @{ Path = 'E:\CURSOR\SKILLS';               Id = 'cursor-agent-skills' }
    @{ Path = 'E:\CURSOR\IO_ASSISTANT_SKILLS'; Id = 'io-assistant-skills' }
)

$TmpDir = 'E:\CURSOR\tmp'
if (-not (Test-Path -LiteralPath $TmpDir)) {
    New-Item -ItemType Directory -Path $TmpDir -Force | Out-Null
}
$LogFile = Join-Path $TmpDir 'auto-push-canonical-repos.log'

function Write-Log([string]$Message) {
    $line = '{0:s} {1}' -f (Get-Date), $Message
    Add-Content -LiteralPath $LogFile -Value $line -Encoding utf8
}

foreach ($repo in $Repos) {
    $root = $repo.Path
    $id   = $repo.Id

    if (-not (Test-Path -LiteralPath (Join-Path $root '.git'))) {
        Write-Log "SKIP no git: $id ($root)"
        continue
    }

    $killSwitch = Join-Path $root '.no-auto-push'
    if (Test-Path -LiteralPath $killSwitch) {
        Write-Log "SKIP .no-auto-push: $id"
        continue
    }

    Push-Location -LiteralPath $root
    $skipPush = $false
    $branch = (git rev-parse --abbrev-ref HEAD 2>$null).Trim()

    if (-not $branch) {
        Write-Log "ERR no branch: $id"
    }
    elseif ($DryRun) {
        Write-Log "[DRY] $id branch=$branch"
    }
    else {
        $fetchOut = git fetch origin 2>&1 | Out-String
        if ($LASTEXITCODE -ne 0) {
            Write-Log "FETCH_FAIL $id : $fetchOut"
            $skipPush = $true
        }
        else {
            $pullOut = git pull --rebase --autostash 2>&1 | Out-String
            if ($LASTEXITCODE -ne 0) {
                if ($pullOut -match '(?i)no upstream|no tracking information|There is no tracking information') {
                    # ok
                }
                else {
                    Write-Log "PULL_REBASE_FAIL $id : $pullOut"
                    $skipPush = $true
                }
            }
            if (-not $skipPush) {
                $dirty = git status --porcelain
                if ($dirty) {
                    git add -A 2>&1 | Out-Null
                    $msg = 'chore(auto): sync {0:s}' -f (Get-Date)
                    git commit -m $msg --no-verify 2>&1 | Out-Null
                    if ($LASTEXITCODE -eq 0) {
                        Write-Log "COMMIT_OK $id"
                    }
                    else {
                        Write-Log "COMMIT_NONE $id"
                    }
                }
                else {
                    Write-Log "CLEAN $id"
                }

                $pushOut = git push origin $branch 2>&1 | Out-String
                if ($LASTEXITCODE -eq 0) {
                    Write-Log "PUSH_OK $id"
                }
                else {
                    Write-Log "PUSH_FAIL $id : $pushOut"
                }
            }
        }
    }

    Pop-Location
}

Write-Log '--- end ---'
