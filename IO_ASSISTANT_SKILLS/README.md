# IO_ASSISTANT_SKILLS — канон ИОшник / YAML / 4diac (FORTE)

Здесь хранятся **регламенты и плейбуки** для работы агента по контуру: ИОшник (Excel, АСДУ), адресация SCADA, YAML, FORTE/4diac. Это **не** общая коллекция Cursor Skills из `E:\CURSOR\SKILLS` — см. различие ниже.

## GitHub

- Репозиторий: **https://github.com/mazay75/io-assistant-skills** (приватный по умолчанию; видимость меняется в Settings репозитория).

Локальный канон на ПК: **`E:\CURSOR\IO_ASSISTANT_SKILLS`**. Эталоны YAML — в **`E:\CURSOR\Клод\01_CORE`** (см. `00_START_HERE.md`).

## Чем это отличается от `E:\CURSOR\SKILLS`

| Дерево | Содержание |
|--------|------------|
| **`IO_ASSISTANT_SKILLS`** (этот каталог) | MASTER_PLAYBOOK, **`yaml-how-to-build/SKILL.md`** (навигатор «Как собирать ямл-файл»), **`12_YAML_PLAYBOOK.md`**, 4diac playbook, папка **Стандарты** (в т.ч. bump для **Markdown→PDF**-поставок — отсылка на скилл в `SKILLS\06-docs-pipeline\…`), сценарии под ИОшник/YAML |
| **`E:\CURSOR\SKILLS` → repo `cursor-agent-skills`** | Широкие Cursor Skills: Alpha SCADA, Moxa, инструменты Cursor, см. карту источников в том репозитории |

## С чего начать чтение

Файл **`00_START_HERE.md`** — обязательный порядок чтения перед задачами по этому контуру.

## Рабочий цикл (Git)

Один источник правды — эта папка на `E:`. Команды push и связь с репозиторием `SKILLS` без дублей: см. **`E:\CURSOR\SKILLS\WORKFLOW_GIT.md`**.

## История README

| Версия | Дата | Что |
| --- | --- | --- |
| v1.3 | 2026-06-02 | В таблице каталога: навигатор **`yaml-how-to-build`** к YAML-плейбуку. |
| v1.2 | 2026-05-17 | В таблице vs `SKILLS`: упоминание **Markdown→PDF** в `Стандартах` и скилле `md-to-pdf-pandoc-edge`. |
| v1.1 | 2026-05-17 | Ссылка на `WORKFLOW_GIT.md`; зеркало под `SKILLS\IO_ASSISTANT_SKILLS\` снято |
| v1.0 | 2026-05-17 | Первое описание; связка с GitHub `io-assistant-skills`, таблица vs `SKILLS` |
