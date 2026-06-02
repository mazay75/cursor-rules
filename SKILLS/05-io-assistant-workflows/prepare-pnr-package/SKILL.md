---
name: prepare-pnr-package
description: Prepare a complete PNR handoff package from IOSHNIK/ASDU artifacts with a field validation checklist and execution order. Use when the user asks to assemble a commissioning package, readiness checklist, or on-site verification plan.
---

# Prepare PNR Package

## Scope

Use this skill to produce a clean package for site commissioning (ПНР).

## Mandatory pre-read

Before package assembly, read:

1. `E:\CURSOR\PROJECT ИОШНИК И ЯМЛЫ\00_ПАМЯТКА_ПЕРЕД_СМЕНОЙ_ЧАТА.md`
2. `E:\CURSOR\IO_ASSISTANT_SKILLS\00_START_HERE.md`
3. Все файлы в `E:\CURSOR\IO_ASSISTANT_SKILLS\Стандарты`

## Required package content

На диске имеет смысл заранее раскладывать артефакты по дереву объекта в `WORK_CURSOR` (категории/типы из реестра и стандартные подпапки) — см. скилл **`work-cursor-objects-folder-tree`** (`E:\CURSOR\SKILLS\05-io-assistant-workflows\work-cursor-objects-folder-tree\SKILL.md`).

- Latest IOSHNIK file (`.xlsx`) with new version if updated.
- ASDU-ready sheet included and validated.
- PNR checklist with critical verification points.
- Short report: what was checked, what remains risky.

## Technical constraints

- Keep SCADA addressing policy unchanged:
  - `%MW0..%MW3` bits
  - `%MW4..%MW5` аварии
  - `%MW6` reserve
  - `%MW7+` analog/numeric
  - `%MW16` command
- Do not remove reserves.
- Do not change user-approved wording.

## PNR critical checks

- DI/DO channel mapping against scheme.
- AI/AO ranges and scaling sanity.
- Alarm triggering and reset behavior.
- Command execution path (`cmd`) and feedback.
- Communication integrity with upper level.

## Commissioning order

1. Communication and controller health.
2. Discrete I/O loop checks.
3. Analog signal checks and scaling.
4. Alarm verification.
5. Command path verification.
6. Final ASDU signal confirmation.

## Output format

Return:

1. `Состав пакета` (list of files/artifacts)
2. `Критические точки проверки` (short checklist)
3. `План ПНР` (ordered steps for on-site execution)
