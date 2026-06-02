---
name: leningrad-exhaust-signal-canon
description: >-
  Единый канон имён и наименований сигналов вытяжек Ленинградский вокзал (В, ВВр, ВМО).
  Use when unifying var/title/%MW across IOSHNIK, applying Сводка_сигналов v1.1, validating
  exhaust signal naming, or batch-renaming IOSHNIK at Leningradskiy vokzal ventilation.
version: 1.7
---

# Канон сигналов вытяжек — Ленинградский вокзал

## Когда применять

- Унификация **имя + наименование + %MW** по всем ИОшникам вытяжек.
- Правка **`Сводка_сигналов_вытяжки_Ленинградский_vX.Y.xlsx`** пользователем → batch apply.
- Проверка «не разъехались ли тексты/vars между шкафами».

**Оформление листов (шапка, АСДУ, границы, freeze):** скилл **`iohnik-sheet-format\SKILL.md`** — читать **вместе** с этим файлом.

**Прошивка / LogicBox / ноут (ШСАУ-В1и):** скилл **`leningrad-v1i-logicbox-deploy\SKILL.md`** — не смешивать с batch-каноном имён.

## Источник истины

**`E:\CURSOR\WORK_CURSOR\ОБЪЕКТЫ\Ленинградский вокзал\СИСТЕМЫ\вентиляция\Сводка_сигналов_вытяжки_Ленинградский_v1.4.xlsx`**

**Решения пользователя:** **`LENINGRAD_EXHAUST_DECISIONS.md`** (в `build-ioshnik-from-scheme`).

Детали: **`E:\CURSOR\IO_ASSISTANT_SKILLS\build-ioshnik-from-scheme\LENINGRAD_EXHAUST_CANON.md`**

## Обязательно

1. Прочитать **`00_VERSION_BUMP_MANDATORY.md`** — save только **новая** `_vX.Y`.
2. **Не** заполнять пустые ячейки сетки %MW (fan2 на single-fan).
3. Pre-save: **`validate_exhaust_canon_workbook`** — пустой список issues.
4. После правки основного листа — **`rebuild_asdu_from_main`** (АСДУ **только** так, **не вручную**) + **`repair_workbook_section_headers`**.

## Рабочий процесс (зафиксировано)

| Шаг | Кто | Что |
| --- | --- | --- |
| 1 | **Вы** | Правки в **Сводка_…_vX.Y.xlsx** |
| 2 | **Агент** | Bump сводки + **`batch_apply_exhaust_canon.py`** → все ИОшники |
| 3 | **Агент** | На каждом файле: основной лист → **авто-пересборка АСДУ** (`rebuild_asdu_from_main`) |

**АСДУ руками не трогаем** — имя и наименование с основного листа должны **сразу** отразиться на АСДУ.

## Команды

```bash
# Один шкаф (из Python)
from leningrad_exhaust_canon import apply_exhaust_canon
from validate_exhaust_canon import validate_exhaust_canon_workbook

# Пакет всех шкафов
python E:\CURSOR\IO_ASSISTANT_SKILLS\build-ioshnik-from-scheme\batch_apply_exhaust_canon.py
```

## Dual-fan vs single-fan

| | Single (В, ВМО) | Dual (ВВр) |
| --- | --- | --- |
| **Тип I2** | **`В`** / **`В(ПЧ)`**; **`ВМО`** / **`ВМО(ПЧ)`** — `(ПЧ)` только при ПЧ на DI | **`ВВр`** (без `(ПЧ)`, ПЧ на объекте нет) |
| Моточасы | wEH01, wEH11, wEM01 @ %MW30-32 | wEH01/11/01 + wEH02/12/02 @ 30-35 |
| Fan2 MW | **не создавать** на пустых строках | %MW1.5-1.9, %MW5.x |
| Детекция | I2 ≠ ВВр, нет fan2 vars | I2 = ВВр или fan2 vars |

## Имена var (camelCase)

| Расшифровка / речь | В файлах |
| --- | --- |
| «x-status-remote» | **`xStatusRemote`** |
| «x-status-block» | **`xStatusBlock`** |
| «xstartstop pdu» | **`xStartStop_PDU`** |

## Bump версии

- **`_vX.Y`:** **`Y` = 0…9**; после **`v1.9`** → **`v2.0`**, не **`v1.10`**; после **`v2.9`** → **`v3.0`**, не **`v2.10`**.
- Модуль: **`ioshnik_version.py`** в `build-ioshnik-from-scheme`.

## STOP-лист

- **Не** править YAML/conf.yml в той же задаче без явного запроса.
- **Не** выдумывать тексты — только **Сводка v1.4+**.
- **Не** править лист **АСДУ** вручную — только `rebuild_asdu_from_main`.
- **Не** save при validate ≠ [].
- **Не** использовать **`vX.10`** / **`vX.11`** в имени `перечень сигналов …` или `Сводка_…` — только **`v(X+1).0`** после `.9`.

## Связь

- **`leningrad-v1i-logicbox-deploy/SKILL.md`** — V1i: 4diac, lbconf/lbota, conf.yml, debian-build
- **`iohnik-sheet-format/SKILL.md`** — оформление Excel (шапка, АСДУ, medium, freeze)
- `build-ioshnik-from-scheme/SKILL.md` — общий ИОшник
- `VVR_REFERENCE.md` — dual-fan MW (адреса)
- `ioshnik-vvr-dual-fan.mdc` — правило ВВр

## Реестр `Реестр_систем_вентиляции_Ленинградский_вокзал_vX.Y.xlsx`

Каноничный путь: `E:\CURSOR\WORK_CURSOR\ОБЪЕКТЫ\Ленинградский вокзал\таблицы\`

### Лист «Вытяжки» — колонки

| Колонка | Назначение |
| --- | --- |
| C1 = «Шкаф (ШСАУ)» | Имя шкафа |
| C2 = «Тип» | Тип системы |
| C4 = «Программа готова?» | Статус артефактов |
| C5 = «Примечание» | Номер помещения / назначение |
| C6 = «Примечание2» | Статус проверки на лаб. ПЛК |

### Правило отметки «проверено» (ОБЯЗАТЕЛЬНО при bump реестра)

Когда пользователь подтверждает проверку системы на лабораторном ПЛК:

1. `Примечание2` (col 6) → **`"проверено, готово к загрузке на объекте"`**
2. Ячейки **C1–C6** той же строки → заливка **зелёным** (тот же цвет, что у ШСАУ-В1и):

```python
from openpyxl.styles import PatternFill
from openpyxl.styles.colors import Color

VERIFIED_FILL = PatternFill(
    fill_type="solid",
    fgColor=Color(theme=6, tint=0.7999816888943144, type="theme")
)
for c in range(1, 7):
    ws.cell(row, c).fill = VERIFIED_FILL
ws.cell(row, 6).value = "проверено, готово к загрузке на объекте"
```

**Нельзя** отметить текст без цвета — неполная операция.  
**Нельзя** красить без записи текста.

### Лист «Чеклист программы» — обновлять по завершении полного цикла

| Колонка | Содержимое |
| --- | --- |
| C3 = YAML | `да` / `нет` |
| C4 = 4diac | `да` / `нет` |
| C5 = FBOOT | `да` / `нет` — только после подтверждения прошивки на объекте |
| C6 = BIN | `да` / `нет` |
| C7 = Программа готова? | авто из C3–C6 |

### Bump реестра

- Каноничный шаблон: **`Реестр_систем_вентиляции_Ленинградский_вокзал_vX.Y.xlsx`**
- Правило версии **`vX.Y`**: Y = 0…9; **`v3.9` → `v4.0`**, не `v3.10`.
- **Не** перезаписывать текущий `_vX.Y` — всегда новый файл.

## История

| Версия | Дата | Что |
| --- | --- | --- |
| 1.7 | 2026-05-31 | Раздел **«Реестр»**: отметка «проверено» + обязательная зелёная заливка C1–C6 (theme:6, tint:0.8). |
| 1.6 | 2026-05-27 | Ссылка на **`leningrad-v1i-logicbox-deploy`** (прошивка V1i). |
| 1.5 | 2026-05-20 | Ссылка на **`iohnik-sheet-format`** (оформление листов). |
| 1.4 | 2026-05-20 | Тип **В(ПЧ)** / **ВМО(ПЧ)**; detect_fc_from_scheme. |
