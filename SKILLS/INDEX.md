# Указатель: с чего начать работу под `E:\CURSOR`

**Главный ориентир по слоям (rules, SKILLS, плейбуки, работа проектов):**  
[`00_КАРТА_ИСТОЧНИКОВ_ДЛЯ_АГЕНТА.md`](00_КАРТА_ИСТОЧНИКОВ_ДЛЯ_АГЕНТА.md)

---

## Где что лежит (кратко)

| Назначение | Путь |
| --- | --- |
| Cursor Rules (автоправила IDE) | `E:\CURSOR\.cursor\rules\...` |
| Скиллы агента (`SKILL.md`) | `E:\CURSOR\SKILLS\...` |
| Методология ИО/YAML (плейбуки, не только SKILL) | `E:\CURSOR\IO_ASSISTANT_SKILLS\...` |
| Работа по объектам, копии SCADA и т.п. | `E:\CURSOR\WORK_CURSOR\...` |

---

## Канон агентских SKILL (уборка дублей 2026‑05‑15)

Чтобы один и тот же смысл не жил под разными каталогами, **источники правки** только здесь:

| Тема | Канон в `SKILLS` |
| --- | --- |
| ПНР-пакет | `05-io-assistant-workflows\prepare-pnr-package\` |
| Валидация адресации SCADA | `05-io-assistant-workflows\validate-scada-addressing\` |
| ИОшник из схемы | `IO_ASSISTANT_SKILLS\build-ioshnik-from-scheme\` (**v3.0+**); **ВВр:** `VVR_REFERENCE.md`, `ioshnik-vvr-dual-fan.mdc` |
| Ленинград — вентиляция (маршрут типов В/Вг/ВМО/ВВр) | **`WORK_CURSOR\ОБЪЕКТЫ\Ленинградский вокзал\.cursor\МАРШРУТ_ВЕНТИЛЯЦИЯ_СКИЛЛЫ.md`** (**§2b**/**§2c** триггеры и справочник скиллов) + **`leningrad-ventilation-goal.mdc`** (`alwaysApply`); детали в **`build-ioshnik-from-scheme\`** |
| Протокол Alpha SCADA одной линией | `01-alpha-scada\alpha-scada-session-fasttrack\` |
| Яхромская: DiagSHO, подписи DiagSho (Щ, не ШРО) | `01-alpha-scada\alpha-scada-yakhromskaya-diagsho\` |
| Alpha: сборка IOS без GUI (`devstudio.cli`, `.solution`) | `01-alpha-scada\alpha-devstudio-cli-headless\` |
| Яхромская: хроника 27–29.05.2026 (индекс сессии) | `01-alpha-scada\alpha-scada-yakhromskaya-48h-chronicle\` |
| ARM-A: диски I944/H935, Clonezilla, `ro_redos_clone` | `01-alpha-scada\alpha-scada-arm-a-disk-clone\` |
| Яхромская: туннель, YAAOT, групповое освещение HMI | `01-alpha-scada\alpha-scada-yakhromskaya-tunnel-hmi\` |
| HMI: крест в круге vs «!» (TCP/RTU) | `WORK_CURSOR\02-Alpha-SCADA\guides\Памятка_HMI_индикаторы_связи_Яхромская_v1.0.md` |
| Яхромская: пути OMX/HMI, версии v11.6 | `01-alpha-scada\alpha-scada-yakhromskaya-temp-hmi-v45\` (v2.0) |
| Драйверы Lenovo E14 | `04-system-admin\lenovo-e14-win10-drivers-install\` |
| Сверка схемы PDF ↔ перечень сигналов (CH/DI/DO, PyMuPDF + Excel) | `06-docs-pipeline\schematic-pdf-ioshnik-crosscheck\` |
| Markdown → PDF (pandoc, титул LaTeX, `…_vX.Y.pdf`) | `06-docs-pipeline\md-to-pdf-pandoc-edge\` |
| Корень П3‑В5 без вложенного `p3v5\p3v5` | только `p3v5\SKILL.md` и под-тематические папки `p3v5\…` |
| Стиль ответов + handoff между чатами (начинающий, bump HMI, arm-lab) | `00-user-profile\sergsysth-didactic-beginner-first\` (**v1.3+**); файл **`WORK_CURSOR\02-Alpha-SCADA\guides\HANDOFF_Яхромская_текущая_сессия.md`** |

**Остался ряд технических пар `skills-cursor\…` ⇄ `03-cursor-tools\…`** (слегка расходящиеся `SKILL.md` и лишнее в `skills-cursor\sdk`): правки методологически имеет смысл вести в **`03-cursor-tools`**, синк через Cursor — через **`.cursor\skills-cursor`**, не смешивая доменную АСУ.

Плейбуки ИОшника — **только** `E:\CURSOR\IO_ASSISTANT_SKILLS\` (репо **`mazay75/io-assistant-skills`**); внутри `SKILLS\` второй копии нет — см. [`WORKFLOW_GIT.md`](WORKFLOW_GIT.md).

---

## Что читать в начале типичной задачи ИО/YAML/Alpha

1. `E:\CURSOR\PROJECT ИОШНИК И ЯМЛЫ\00_ПАМЯТКА_ПЕРЕД_СМЕНОЙ_ЧАТА.md`
2. `E:\CURSOR\IO_ASSISTANT_SKILLS\00_START_HERE.md`
3. `E:\CURSOR\IO_ASSISTANT_SKILLS\Стандарты\00_VERSION_BUMP_MANDATORY.md`
4. Профильный скилл в `SKILLS` (например `SKILLS\01-alpha-scada\alpha-scada-session-fasttrack\SKILL.md` или см. таблицы в правилах Alpha).
5. Если пользователь просит **подробные объяснения без жаргона** (или после путаницы терминов) — **`SKILLS\00-user-profile\sergsysth-didactic-beginner-first\SKILL.md`**.
6. Яхромская / HMI / arm-lab **продолжение сессии** — **`WORK_CURSOR\02-Alpha-SCADA\guides\HANDOFF_Яхромская_текущая_сессия.md`** (приложить `@` в чат или явно «по HANDOFF»).
7. **Ленинградский вокзал — вентиляция** (вытяжки): правило объекта **`alwaysApply`** при корне в workspace; агенту — **`Read`** **`МАРШРУТ_ВЕНТИЛЯЦИЯ_СКИЛЛЫ.md`**; при фразах «собрать ИОшник / yaml / программу» — **§2b**; при документах, Excel-оформлении перечня, заказчике — **§2c**; затем **§2a** при необходимости.

---

## Файлы в корне `SKILLS`

| Файл | Назначение |
| --- | --- |
| `README.md` | Коротко: что за эта папка |
| `00_КАРТА_ИСТОЧНИКОВ_ДЛЯ_АГЕНТА.md` | **Карта слоёв** — главная для понимания «где канон» |
| `INDEX.md` | этот файл — быстрый preflight список |
| `important-notes.txt` | Переносимые заметки |
| `00_FOLDER_INDEX_RU.txt` | Указатель структуры `E:\CURSOR` (если ведётся) |

---

## История этого INDEX

| Версия | Дата | Что |
| --- | --- | --- |
| v3.1 | 2026-05-31 | Ленинград: **`МАРШРУТ`** §2c (документы, Excel, заказчик); п.7 preflight. |
| v3.0 | 2026-05-31 | Ленинград: **`МАРШРУТ`** §2b (триггеры задач); п.7 preflight. |
| v2.9 | 2026-05-31 | Ленинград: **`МАРШРУТ`** §2a в таблице канона и в п.7 preflight. |
| v2.8 | 2026-05-31 | Ленинград вентиляция: **`МАРШРУТ`** + **`leningrad-ventilation-goal`** (`alwaysApply`); строка в таблице канона + п.7 preflight. |
| v2.7 | 2026-05-29 | Chronicle 48h, disk-clone, tunnel-hmi; navigator v3.0; очередь v11.8. |
| v2.6 | 2026-05-27 | Alpha: **`alpha-devstudio-cli-headless`** (CLI build IOS, деплой cfg). |
| v2.5 | 2026-05-27 | Alpha: **`alpha-scada-yakhromskaya-diagsho`**, обновлены navigator + fasttrack; INDEX DiagSHO. |
| v2.4 | 2026-05-18 | Канон: добавлен **`06-docs-pipeline\schematic-pdf-ioshnik-crosscheck`** (PDF-схема vs ИОшник). |
| v2.3 | 2026-05-17 | В таблицу канона добавлен **`06-docs-pipeline\md-to-pdf-pandoc-edge`** (поставочный PDF, `…_vX.Y`). |
| v2.2 | 2026-05-17 | Убран зеркальный каталог `SKILLS\IO_ASSISTANT_SKILLS\`; ссылка на [`WORKFLOW_GIT.md`](WORKFLOW_GIT.md) |
| v2.1 | 2026-05-15 | Таблица канона после удаления дублей SKILL из корня и из `SKILLS\IO_ASSISTANT_SKILLS\` для трёх workflow |
| v2.0 | 2026-05-15 | Ссылка на карту слоёв; убран устаревший путь `_chat-start`; актуализирован пример скилла Alpha |
