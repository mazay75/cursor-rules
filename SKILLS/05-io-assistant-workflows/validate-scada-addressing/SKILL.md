---
name: validate-scada-addressing
description: Validate SCADA addressing in IOSHNIK/ASDU files and report violations with a concrete fix plan. Use when the user asks to check MW ranges, cmd location, section order, sorting, address conflicts, or bit/analog overlaps.
---

# Validate SCADA Addressing

## Scope

Use this skill to audit SCADA addressing quality before delivery.

## Mandatory pre-read

Before validation, read:

1. `e:/YandexDisk/ОТДЕЛ ИТ/PROJECT ИОШНИК И ЯМЛЫ/00_ПАМЯТКА_ПЕРЕД_СМЕНОЙ_ЧАТА.md`
2. `e:/YandexDisk/Cursor/IO_ASSISTANT_SKILLS/00_START_HERE.md`
3. All files in `e:/YandexDisk/Cursor/IO_ASSISTANT_SKILLS/Стандарты`

## Validation rules

- `%MW0..%MW3`: only bit signals (`%MWx.y`).
- `%MW4..%MW5`: аварии.
- `%MW6`: reserve (or аварии extension if explicitly documented).
- `%MW7+`: analog/numeric values and setpoints (`%MWx`).
- `%MW16`: command `cmd` by default.
- Do not mix bit and analog/numeric addressing inside one word.
- Do not allow duplicate SCADA addresses unless an intentional special case is documented.

## ASDU structure checks

- Section order must be:
  1. `ПАРАМЕТРЫ`
  2. `АВАРИИ`
  3. `УСТАВКИ`
  4. `КОМАНДЫ`
- Inside each section, addresses must be sorted ascending.
- Main sheet physical `DI/DO/AI/AO` must have no SCADA address (or `—`, if this style is adopted in the file).

## Checklist

- [ ] No bit/analog overlaps in one word.
- [ ] `cmd` is in `%MW16` (unless user override exists).
- [ ] MW ranges are respected.
- [ ] No accidental duplicate addresses.
- [ ] ASDU sections are in correct order.
- [ ] Sorting is ascending inside each ASDU section.
- [ ] Reserves are present and not removed.

## Output format

Return exactly 3 blocks:

1. `Ошибки`
   - grouped by type: range, overlap, duplicate, order, sorting, reserve
2. `План исправления`
   - minimal sequence of corrective actions
3. `Статус`
   - `ОК` or `Нужна доработка`
