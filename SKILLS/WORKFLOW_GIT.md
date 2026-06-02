# Рабочий цикл: два репозитория без дублей

**Идея:** один источник правды для каждого типа артефакта; никакой второй копии плейбуков ИОшника внутри `SKILLS/`.

## Где что лежит

| Что правите | Локальная папка | GitHub | Комментарий |
|-------------|-----------------|--------|-------------|
| Плейбуки ИО/YAML/4diac, **Стандарты**, зеркало **Cursor rules** (`cursor-rules/`) | `E:\CURSOR\IO_ASSISTANT_SKILLS\` | **`mazay75/io-assistant-skills`** | Единственный канон текста; в репозитории также папка **`cursor-rules/`** — бэкап `version-bump-before-save.mdc` и `ioshnik-preflight-and-scada.mdc` (рабочая IDE-копия: `E:\CURSOR\.cursor\rules\`). |
| Cursor Skills (`SKILL.md`), Alpha, инструменты | `E:\CURSOR\SKILLS\` | **`mazay75/cursor-agent-skills`** | Без вложенного `IO_ASSISTANT_SKILLS/` |

Эталоны YAML по-прежнему в `E:\CURSOR\Клод\01_CORE` (см. плейбуки в каноне).

## Минимальные команды после правок

**Канон ИОшника:**

```powershell
Set-Location "E:\CURSOR\IO_ASSISTANT_SKILLS"
git add .
git status
git commit -m "Кратко: суть правки"
git push
```

**Скиллы Cursor:**

```powershell
Set-Location "E:\CURSOR\SKILLS"
git add .
git status
git commit -m "Кратко: суть правки"
git push
```

## Чего не делать

- Не восстанавливать каталог `SKILLS\IO_ASSISTANT_SKILLS\` — это снова размножит рассинхрон.
- Не смешивать один общий `git` на весь `E:\CURSOR`, если не готовы к гигантским коммитам: корень по-прежнему с `.gitignore` на вложенные репо.

## Автокоммит и автопуш (Windows)

**Назначение:** раз в час (по задаче планировщика) — `git fetch`, при необходимости `pull --rebase`, при любых локальных изменениях — **автоматический коммит** с сообщением `chore(auto): sync …`, затем **`push`**. Лог: `E:\CURSOR\tmp\auto-push-canonical-repos.log`.

### Один раз: включить автоматизацию

В PowerShell (от своего пользователя Windows, где уже работает `git push` вручную):

```powershell
Set-Location "E:\CURSOR\SKILLS\scripts"
powershell -ExecutionPolicy Bypass -File ".\Register-AutoPushScheduledTask.ps1"
```

### Отключить

```powershell
Set-Location "E:\CURSOR\SKILLS\scripts"
powershell -ExecutionPolicy Bypass -File ".\Unregister-AutoPushScheduledTask.ps1"
```

### Временно не трогать один из репозиториев

В **корне** нужного каталога (`SKILLS` или `IO_ASSISTANT_SKILLS`) создать пустой файл **`.no-auto-push`** — скрипт пропускает только его.

### Важно понимать риски

- Попадут в Git **все** незакоммиченные правки раз в час, в том числе черновики; при совместной работе возможны **конфликты** после `pull --rebase` — тогда задача допишет в лог ошибку и потребует ручной разборки.
- Используется **`git commit --no-verify`** (минусы pre-commit-хуков автоматизации).
- ПК должен быть **включён** в момент срабатывания задачи; учёт данные HTTPS GitHub уже должны быть сохранены (Credential Manager).
- Прогон вручную: `powershell -ExecutionPolicy Bypass -File "E:\CURSOR\SKILLS\scripts\auto-push-canonical-repos.ps1"`; пробный режим без git: добавить параметр `-DryRun`.

Скрипты: **`scripts/auto-push-canonical-repos.ps1`**, регистрация — **`scripts/Register-AutoPushScheduledTask.ps1`**.

## История

| Версия | Дата | Что |
| --- | --- | --- |
| v1.3 | 2026-05-17 | Таблица «Где что лежит»: зеркало **`cursor-rules/`** в **`io-assistant-skills`** (бэкап правил bump / preflight для IDE). |
| v1.2 | 2026-05-17 | Скрипты без комментария `@{…}` в `try` (парсер PS5); лог только `auto-push-canonical-repos.log` |
| v1.1 | 2026-05-17 | Автопуш через планировщик (`scripts/auto-push-canonical-repos.ps1`) |
| v1.0 | 2026-05-17 | Первый регламент после удаления зеркала плейбуков из `SKILLS/` |
