# Сборка <DOC>.md -> <DOC>.pdf через pandoc (HTML fragment + TOC) и Edge headless.
# Эталонный сценарий из скилла md-to-pdf-pandoc-edge.
#
# Параметры:
#   -Doc <name>   - базовое имя документа (без расширения). Файлы должны быть в той же папке.
#
# Файлы рядом со скриптом (имена строятся как "<DOC>-…"):
#   <DOC>.md                     источник, UTF-8 без BOM
#   <DOC>-meta.yml               YAML-метаданные (toc-title и т.п.), UTF-8
#   <DOC>-fragment.tpl.html      pandoc-шаблон
#   <DOC>-cover.inc.html         обложка, UTF-8
#   <DOC>-footer.inc.html        футер,   UTF-8
#   _letter-template.html        общая HTML-оболочка с <section class="cover">
#
# Промежуточные (можно gitignore):
#   _<DOC>-body.frag.html
#   _<DOC>.html
#
# Результат:
#   <DOC>.pdf

[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)] [string]$Doc
)

$ErrorActionPreference = 'Stop'

$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$src       = Join-Path $dir "$Doc.md"
$letter    = Join-Path $dir '_letter-template.html'
$tplPath   = Join-Path $dir "$Doc-fragment.tpl.html"
$metaPath  = Join-Path $dir "$Doc-meta.yml"
$coverPath = Join-Path $dir "$Doc-cover.inc.html"
$footerPath= Join-Path $dir "$Doc-footer.inc.html"
$fragPath  = Join-Path $dir "_$Doc-body.frag.html"
$htmlOut   = Join-Path $dir "_$Doc.html"
$pdfOut    = Join-Path $dir "$Doc.pdf"

foreach ($p in @($src, $letter, $tplPath, $metaPath, $coverPath, $footerPath)) {
    if (-not (Test-Path $p)) { throw "Missing file: $p" }
}

$html = Get-Content $letter -Raw -Encoding UTF8
$idx  = $html.IndexOf('<section class="cover">')
if ($idx -lt 0) { throw 'Missing <section class="cover"> in _letter-template.html' }
$head = $html.Substring(0, $idx)
$head = $head -replace '<title>[^<]*</title>', "<title>$Doc</title>"

# ВАЖНО: не перехватывать stdout pandoc в переменную (PS 5.1 ломает UTF-8). Пишем в файл.
$pandocArgs = @(
    $src,
    '-f','markdown+yaml_metadata_block',
    '-t','html',
    '--wrap=none',
    '--standalone',
    '--template', $tplPath,
    '--toc','--toc-depth=2',
    '--metadata-file', $metaPath,
    '-o', $fragPath
)
$pErr = & pandoc @pandocArgs 2>&1
if ($LASTEXITCODE -ne 0) { throw "pandoc failed: $pErr" }
if (-not (Test-Path $fragPath)) { throw "pandoc did not create $fragPath" }

$fragment = [System.IO.File]::ReadAllText($fragPath, [System.Text.UTF8Encoding]::new($false))
$cover    = [System.IO.File]::ReadAllText($coverPath, [System.Text.UTF8Encoding]::new($false))
$footer   = [System.IO.File]::ReadAllText($footerPath,[System.Text.UTF8Encoding]::new($false))

$full = $head + $cover + $fragment + $footer
# UTF-8 с BOM для Edge через file:/// на Windows.
[System.IO.File]::WriteAllText($htmlOut, $full, [System.Text.UTF8Encoding]::new($true))
Write-Host "Wrote: $htmlOut"

$edge = "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe"
if (-not (Test-Path $edge)) { $edge = "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe" }

if (-not (Test-Path $edge)) {
    Write-Warning "Edge not found; open $htmlOut and Print to PDF manually."
    return
}

$uriPath = $htmlOut.Replace('\','/')
if ($uriPath -match '^[A-Za-z]:') { $uriPath = '/' + $uriPath }
$fileUri = 'file://' + $uriPath

Remove-Item $pdfOut -ErrorAction SilentlyContinue
& $edge --headless --disable-gpu --no-pdf-header-footer `
        --run-all-compositor-stages-before-draw --virtual-time-budget=10000 `
        --print-to-pdf="$pdfOut" $fileUri

# Edge пишет PDF не мгновенно; ждём появления файла нетривиального размера.
$deadline = (Get-Date).AddSeconds(12)
while ((Get-Date) -lt $deadline) {
    if ((Test-Path $pdfOut) -and ((Get-Item $pdfOut).Length -gt 1000)) { break }
    Start-Sleep -Milliseconds 400
}

if (Test-Path $pdfOut) {
    Write-Host "PDF: $pdfOut"
} else {
    Write-Warning "PDF failed; open in Edge manually: $htmlOut"
}
