---
name: md-to-pdf-pandoc-edge
version: "1.3"
description: >-
  Build professional Russian/Cyrillic PDF on Windows from Markdown: (A) pandoc
  → HTML + Edge headless --print-to-pdf (TOC, links, inline SVG); or (B) pandoc
  + XeLaTeX for a custom title page ({=latex}) and versioned deliverable
  <stem>_vX.Y.pdf. Use for guides, instructions, memos, or fixing Cyrillic/TOC;
  for (B) also enforce 00_VERSION_BUMP_MANDATORY (no __build suffixes). For PDF
  schematic vs Excel IO cross-checks see schematic-pdf-ioshnik-crosscheck.
---

# Markdown → PDF: pandoc + Edge headless (Windows / Cyrillic)

## Когда применять

Применять этот скилл, когда нужно:

- собрать **PDF-руководство, гайд, памятку, инструкцию** из одного `.md`-файла;
- обеспечить **корректную кириллицу** в PDF на Windows (часто всплывает «кракозябры»);
- получить **кликабельный TOC**, кликабельные внутренние якоря и кликабельные ссылки на локальные файлы (`file:///…`);
- встроить **схемы/диаграммы** в виде inline SVG (надёжнее Mermaid в headless-режиме);
- пересобрать существующий гайд (`build-…-guide.ps1`) с минимальными правками.

Если задача — единичный текстовый документ в Word/PDF без диаграмм, можно обойтись и без этого пайплайна. Использовать, когда документ повторяемый и будет пересобираться.

Если нужен **поставочный PDF** с **отдельной титульной страницей LaTeX** (цветной блок, «Редакция X.Y»), одним исходником `.md` и жёстким **именем файла = базовое имя + `_vX.Y`**, используйте раздел **«Поставочный PDF: pandoc + XeLaTeX»** ниже — это не заменяет Edge-пайплайн для длинных гайдов с кликабельным TOC, а **дополняет** его.

## Поставочный PDF: pandoc + XeLaTeX (один `.md`, версия в имени)

### Когда так

- Короткая методичка/алгоритм для передачи заказчику или в базу знаний: **читатель открывает только PDF**, не Markdown.
- Нужен **выразительный титул** (произвольная вёрстка) → блок `{=latex}` в `.md` после YAML front matter, затем `\newpage` и обычное тело.

### Именование выходного файла (канон, согласован с `00_VERSION_BUMP_MANDATORY.md`)

| Правило | Смысл |
| --- | --- |
| **Только** `<логическое_имя>_vX.Y.pdf` | В имя входят **наименование документа** и **номер редакции**. Вся смена редакции — **в `_vX.Y`**. |
| **Запрещено** | Технические хвосты вроде **`__build`**, `_draft`, `_tmp`, `_fixed` и любые «временные» имена **рядом** с поставкой. |
| Синхронизация | Поле YAML **`revision: "X.Y"`** (или принятый у вас формат), **та же** цифра на титуле в LaTeX и в имени `…_vX.Y.pdf`. |
| Любая правка **текста по смыслу** | Поднять `revision` и собрать **новый** `…_v(n+1).pdf`. **Нельзя** оставлять ту же `vX.Y`, если содержимое уже другое. |
| Файл PDF **занят** (открыт просмотрщиком) | **Не** писать в `…__build.pdf`. Либо попросить закрыть PDF и пересобрать то же `vX.Y` (если это ещё не сданная копия и bump не требуется), либо **сделать следующую редакцию** `v(n+1)` и сохранить под новым именем (предпочтительно при уже внесённых правках в текст). |
| Старые PDF в папке | Предыдущие `…_vX.Y.pdf` **не удалять** без явного запроса — это снимки редакций. |

Пример рабочей папки: `E:\CURSOR\tmp\docs_motochasy_EH_EM\` (`algoritm_motochasy_EH_EM.md` → `algoritm_motochasy_EH_EM_v1.4.pdf`).

### Содержимое: что не попадает в поставку «для людей»

- В **теле**, которое уходит в PDF, **не** вставлять инструкции про **предпросмотр Markdown**, горячие клавиши IDE, «откройте `.md`» — читатель держит только PDF.
- Служебные HTML-комментарии `<!-- … -->` в исходнике для автора **можно** оставлять: в типовой сборке pandoc → LaTeX они **не** печатаются.
- Формальную строку «Конец документа» в поставку **не** добавлять, если не оговорено иначе — документ заканчивается последним содержательным разделом.

### Сборка (Windows, MiKTeX)

Проверено: **DejaVu** через `fontspec` может отсутствовать; надёжнее системные шрифты:

```powershell
Set-Location "E:\path\to\doc-folder"
pandoc "document.md" -o "document_v1.4.pdf" `
  --pdf-engine=xelatex `
  -V mainfont="Times New Roman" `
  -V monofont="Consolas"
```

Перед `-o` убедиться, что **`revision` в YAML и суффикс в имени совпадают**.

Стиль текста (обучающий, по-русски): см. [`didactic-tech-writing`](../didactic-tech-writing/SKILL.md) (раздел **Alpha SCADA `Инструкция_*`**, чек-лист [`ALPHA_HMI_INSTRUCTION_STYLE.md`](../didactic-tech-writing/ALPHA_HMI_INSTRUCTION_STYLE.md)).

**Alpha SCADA, каталог поставки:** `E:\CURSOR\WORK_CURSOR\02-Alpha-SCADA\guides\` — имена `Инструкция_*_vX.Y`, сборка через `guides\_assets\build-pdf.ps1` (правило `alpha-scada-instruction-filenames.mdc`). Пример: `build-instrukciya-hmi-yakhromskaya-tobribbon-proekt.ps1`.

### Связь с версионированием

- **`E:\CURSOR\IO_ASSISTANT_SKILLS\Стандарты\00_VERSION_BUMP_MANDATORY.md`** — обязательный bump для любого изменения по смыслу.
- В ответе пользователю после правок — блок **«Версии в этом ответе»** (правило `version-bump-before-save.mdc`).

## Идея пайплайна (Edge)

```text
.md (UTF-8 без BOM)
   │  pandoc -f markdown+yaml_metadata_block -t html
   │         --standalone --template fragment.tpl.html
   │         --toc --toc-depth=2 --metadata-file meta.yml
   ▼
HTML-фрагмент с <nav id="TOC"> + содержимым
   │  (склейка в PowerShell с обложкой и футером, UTF-8 + BOM)
   ▼
сводный .html
   │  Edge headless --print-to-pdf
   │       --run-all-compositor-stages-before-draw --virtual-time-budget=10000
   ▼
.pdf
```

Это работает на «чистой» Windows-машине без LaTeX/xelatex и без браузерных расширений.

## Зависимости

| Что | Зачем | Как поставить |
| --- | --- | --- |
| **pandoc** ≥ 2.19 | Markdown → HTML | `winget install JohnMacFarlane.Pandoc` или `choco install pandoc` |
| **Microsoft Edge** (Chromium) | Печать HTML → PDF | стандартный, проверить `${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe` |
| **PowerShell 5.1** или новее | склейка/запуск | в составе Windows |
| **MiKTeX** (или иной LaTeX + `xelatex`) | только для режима **«Поставочный PDF: pandoc + XeLaTeX»** | установка дистрибутива LaTeX; первый прогон может тянуть пакеты |

Для пайплайна **через Edge** LaTeX **не нужен**. Для режима **XeLaTeX** Edge не используется — PDF делает движок LaTeX.

## Структура рабочей папки

Рекомендуется на каждый документ держать самодостаточную папку:

```text
guides/<doc-name>/
├── <doc-name>.md                   # источник (UTF-8 без BOM)
├── <doc-name>-meta.yml             # YAML-метаданные для pandoc (UTF-8)
├── <doc-name>-fragment.tpl.html    # pandoc-шаблон, см. ниже
├── <doc-name>-cover.inc.html       # обложка (UTF-8)
├── <doc-name>-footer.inc.html      # футер  (UTF-8)
├── _letter-template.html           # «оболочка» (HEAD + CSS + якорь <section class="cover">)
├── build-<doc-name>.ps1            # сборочный скрипт
├── _<doc-name>-body.frag.html      # промежуточный артефакт pandoc (gitignore)
├── _<doc-name>.html                # промежуточный собранный HTML (gitignore)
└── <doc-name>.pdf                  # результат
```

Шаблоны и эталонный скрипт лежат рядом с этим скиллом:

- [templates/pandoc-fragment.tpl.html](templates/pandoc-fragment.tpl.html)
- [templates/meta.example.yml](templates/meta.example.yml)
- [templates/cover.example.html](templates/cover.example.html)
- [templates/footer.example.html](templates/footer.example.html)
- [templates/letter-template.example.html](templates/letter-template.example.html)
- [scripts/build-guide.example.ps1](scripts/build-guide.example.ps1)

## Шаги «с нуля»

1. **Положить `.md` в UTF-8 без BOM.** В Cursor/VS Code — `File → Save with Encoding → UTF-8`. Не путать с `UTF-8 with BOM` (для `.md` BOM не нужен).
2. **Скопировать шаблоны** из `templates/` рядом со своим `.md`, переименовать под имя документа.
3. **В YAML-метаданных** (`*-meta.yml`) задать `toc-title: "Содержание"` (и/или другие метаданные). Кириллицу передавать **только через файл**, не через `--metadata key=val` из PowerShell.
4. **В `.md` проставить явные якоря** у глав, на которые будут ссылки:

   ```markdown
   # Зачем это руководство {#about}
   ```

5. **Ссылаться** так:

   - на главу внутри документа: `[см. §3](#about)`;
   - на локальный файл: `[карта XML](file:///E:/CURSOR/.../com2_1.xml)`.

6. **Диаграммы** — см. раздел «Диаграммы» ниже.
7. **Скопировать `build-guide.example.ps1`** в `build-<doc-name>.ps1`, заменить имена файлов, запустить:

   ```powershell
   cd guides\<doc-name>
   .\build-<doc-name>.ps1
   ```

8. Проверить результирующий PDF: открыть, прокликать TOC и ссылки.

## Правило №1: UTF-8 в PowerShell 5.1

Это главный источник «кракозябр». PowerShell 5.1 имеет два независимых места кодировки: **stdin/stdout процесса** и **файловые операции**. Несоблюдение ломает кириллицу даже при правильном исходнике.

| Правило | Почему |
| --- | --- |
| `.md`, `*-meta.yml`, `*-cover.inc.html`, `*-footer.inc.html` — **UTF-8 без BOM** | Pandoc и Edge корректно их читают; BOM в YAML ломает YAML-парсеры. |
| Сводный `_<doc>.html` для Edge — **UTF-8 с BOM** | На Windows у Edge через `file:///` без BOM иногда срывается auto-detect. |
| **Не** перехватывать stdout pandoc в переменную (`$x = & pandoc …`) | В PS 5.1 это конвертит байты в строки через текущую codepage и портит UTF-8. |
| Pandoc писать в **файл** (`-o ...frag.html`), потом читать его `[System.IO.File]::ReadAllText(..., [System.Text.UTF8Encoding]::new($false))` | Обход проблемы выше. |
| Кириллицу в `--metadata key=val` **не передавать** | Аргументы CLI идут через ANSI-codepage. Использовать `--metadata-file meta.yml`. |
| Обложку/футер хранить в **отдельных `.inc.html`-файлах** | Кириллица в PowerShell `here-string` ломается, если файл сохранён не в UTF-8. |

Минимальный safe pattern для пандока в PS:

```powershell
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
$fragment = [System.IO.File]::ReadAllText(
    $fragPath, [System.Text.UTF8Encoding]::new($false)
)
```

Полный пример — в [scripts/build-guide.example.ps1](scripts/build-guide.example.ps1).

## Содержание и кликабельные ссылки

`pandoc --toc` сам по себе **не вставит** TOC, если используется `--standalone` без подходящего шаблона. Чтобы TOC попал в HTML-фрагмент и оказался кликабельным:

1. Использовать **свой шаблон** `pandoc-fragment.tpl.html`:

   ```html
   $if(toc)$
   <nav id="TOC" role="doc-toc">
   $if(toc-title)$
   <div class="toc-title">$toc-title$</div>
   $endif$
   $table-of-contents$
   </nav>
   $endif$
   $body$
   ```

2. Передавать его через `--standalone --template pandoc-fragment.tpl.html`.
3. В `meta.yml` задать `toc-title: "Содержание"` (или другой текст).
4. В `.md` каждой главе, на которую будете ссылаться, дать **явный id**:

   ```markdown
   # Глава {#chap1}
   ## Подраздел {#sec1-2}
   ```

5. Ссылаться через стандартный Markdown:

   - внутренняя: `[см. главу 1](#chap1)`;
   - локальный файл: `[OMX-проект](file:///E:/CURSOR/.../SurstLDL.omx)`.

Pandoc автогенерирует id и для заголовков без `{#…}`, но они зависят от текста; **лучше задавать явно** — стабильнее при переименовании.

## Диаграммы

Mermaid в headless Edge **не успевает прорисоваться** даже с большим `--virtual-time-budget`: в PDF попадает заглушка «Syntax error in text» либо пустое место. Решения по убыванию надёжности:

1. **Inline SVG в `.md`** — самый надёжный вариант. Pandoc отдаёт SVG в HTML как есть, Edge рендерит вектор.
2. Заранее **сгенерированный SVG** (`mermaid-cli`/`mmdc` или drawio), подключённый как `<img src="diagram.svg">` (или встроенный inline).
3. Mermaid через `<script>` — только если документ читается в браузере, не для PDF.

### Inline SVG: подводный камень pandoc + пустые строки

Если в `.md` внутри блока `<svg>…</svg>` оставить **пустые строки**, pandoc интерпретирует разделы как параграфы и заворачивает `<rect>`/`<text>`/`<defs>` в `<p>`. `<p>` — невалидный потомок `<svg>`, и Edge рендерит из такого SVG только подписи без рамок.

**Правило:** хранить SVG-блок **одной непрерывной простынёй**, без пустых строк между элементами. Можно разносить визуально (например, оформлять как `<svg …>{{single line}}</svg>` в одну строку), но безопаснее так:

```html
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 400">
<defs><style>.box{fill:#dbeafe;stroke:#1e40af}</style></defs>
<rect class="box" x="20" y="20" width="200" height="60" rx="8"/>
<text x="120" y="56" text-anchor="middle">Server Alpha</text>
<!-- … все элементы подряд, без пустых строк … -->
</svg>
```

## Обложка, футер, оболочка

Для единообразного вида (как у серий гайдов «M», «IEC-104», «moxa-nport»):

- `_letter-template.html` — общая «оболочка» с `<head>`, CSS и пустым якорем `<section class="cover">`, по которому скрипт обрезает HEAD от тела.
- `*-cover.inc.html` — содержимое обложки конкретного гайда.
- `*-footer.inc.html` — нижний колонтитул/выходные данные.

Скрипт собирает результат как:

```text
HEAD + cover + pandoc-fragment(TOC + body) + footer
```

и пишет всё в один `.html`, который кормит Edge.

## Edge headless: что важно

Команда из работающего конвейера:

```text
msedge.exe --headless --disable-gpu --no-pdf-header-footer ^
           --run-all-compositor-stages-before-draw ^
           --virtual-time-budget=10000 ^
           --print-to-pdf="<out>.pdf" file:///<path>/<doc>.html
```

| Флаг | Зачем |
| --- | --- |
| `--headless --disable-gpu` | стабильная безоконная печать |
| `--no-pdf-header-footer` | убрать URL/дату Edge вверху/внизу страницы |
| `--run-all-compositor-stages-before-draw` | дождаться полной отрисовки до снимка |
| `--virtual-time-budget=10000` | дать времени асинхронным ресурсам/шрифтам |
| `--print-to-pdf="…"` | путь к итоговому PDF |

После запуска **дать Edge время** записать PDF на диск (он не делает это синхронно):

```powershell
$deadline = (Get-Date).AddSeconds(12)
while ((Get-Date) -lt $deadline) {
    if ((Test-Path $pdfOut) -and ((Get-Item $pdfOut).Length -gt 1000)) { break }
    Start-Sleep -Milliseconds 400
}
```

Иначе ложно сработает «PDF failed».

## Когда PDF получается «не таким»

Маленький `pdf-troubleshoot`-чек-лист.

1. **«Кракозябры» по всему документу** → нарушено правило UTF-8: проверить кодировку всех `*.inc.html` и `meta.yml`, и что pandoc писал **в файл**, а не в переменную.
2. **Кириллица только в TOC ломается** → `toc-title` передан через `--metadata` вместо `--metadata-file`.
3. **TOC не появляется** → в pandoc нет `--standalone --template …` или в шаблоне нет блока `$table-of-contents$`.
4. **Ссылки в TOC ведут «никуда»** → нет `id` у заголовков; задать `{#id}` явно или проверить `--id-prefix`.
5. **Диаграмма Mermaid стала «Syntax error in text»** → перевести на inline SVG.
6. **SVG отрисован только текстом, без рамок** → внутри `<svg>` есть пустые строки; склеить SVG в один блок без пустых строк.
7. **PDF не пересобирается / занят** → закрыть его во всех просмотрщиках (особенно в Cursor — он держит PDF открытым).
8. **PDF пустой / 0 байт сразу после запуска Edge** → дать сценарию подождать (см. шаблон выше). Edge пишет файл асинхронно.
9. **Шрифты не те** → в `_letter-template.html` подключить нужный шрифт через `@font-face` или системно установить (Inter, Roboto, IBM Plex Sans). Edge headless **не** грузит шрифты по сети из `file:///`-страниц без явного `font-face`.
10. **Картинки/диаграммы не видны** → пути относительные ломаются при склейке; пользоваться `file:///`-абсолютами либо класть ассеты рядом с итоговым `_<doc>.html`.

## Чек-лист перед коммитом

- [ ] `.md` — UTF-8 без BOM, кириллица читается;
- [ ] У всех целевых заголовков есть `{#id}`;
- [ ] Все `[…](#…)`- и `[…](file:///…)`-ссылки кликаются в PDF;
- [ ] `toc-title` задан в `meta.yml`, в PDF в TOC написано «Содержание»;
- [ ] Все диаграммы — **inline SVG**, без пустых строк внутри `<svg>`;
- [ ] PDF открывается, прокликивается, печатается без артефактов;
- [ ] Если документ — артефакт системы (ИОшник/гайд/спецификация), поднята **версия** документа в соответствии с правилом `00_VERSION_BUMP_MANDATORY.md` (заголовок/имя файла/changelog).

## Расширения и альтернативы

- **Сверка начертательного PDF (EPLAN и т.п.) с ИОшником** — скилл [`schematic-pdf-ioshnik-crosscheck`](../schematic-pdf-ioshnik-crosscheck/SKILL.md) (PyMuPDF: плоский текст + `bbox`, openpyxl).
- **wkhtmltopdf** — раньше был стандартом, сейчас заброшен; в headless-Edge тот же результат и стабильнее.
- **weasyprint** — Python-альтернатива; хорошо со шрифтами, хуже с произвольными SVG. Использовать, если на машине нет Edge (например, чистый Linux-CI).
- **`pandoc --pdf-engine=xelatex`** — для строгих типографских требований и формул. Цена: LaTeX-стек ~1 ГБ и долгое первое скачивание.
- **mermaid-cli (`mmdc`)** — если очень нужны Mermaid-диаграммы: рендерить их **отдельно** в `.svg`, потом подключать как inline.

## История версий

| Версия | Что |
| --- | --- |
| **v1.2** | Отсылка на [`schematic-pdf-ioshnik-crosscheck`](../schematic-pdf-ioshnik-crosscheck/SKILL.md) (сверка PDF-схемы с ИОшником через PyMuPDF + openpyxl). |
| **v1.3** | Ссылка на Alpha `guides\`, `Инструкция_*`, `ALPHA_HMI_INSTRUCTION_STYLE.md`, `alpha-scada-instruction-filenames.mdc`. |
| **v1.1** | Раздел **«Поставочный PDF: pandoc + XeLaTeX»**: имя только `<stem>_vX.Y.pdf`, запрет `__build`/теххвостов, синхронность `revision`/титул/имя файла, bump при любой правке текста, занятость файла, отсутствие Markdown-only подсказок в теле PDF, шрифты Times New Roman/Consolas под MiKTeX; связь с `00_VERSION_BUMP_MANDATORY` и `didactic-tech-writing`. |
| **v1.0** | Первая публикация по итогам выпуска гайда «Moxa NPort + Alpha SCADA на РЕД ОС» (см. `E:\CURSOR\WORK_CURSOR\02-Alpha-SCADA\guides\moxa-nport-guide.pdf`). |
