# -*- coding: utf-8 -*-
"""Pre-save проверки ИОшника ВВр — ловит регрессии из чата 2026-05-19/20."""
from __future__ import annotations

import re
from pathlib import Path

import openpyxl
from openpyxl.worksheet.worksheet import Worksheet

from rebuild_asdu_sheet import (
    ASDU_SECTION_NAMES,
    MAIN_SHEET_SECTION_NAMES,
    _is_asdu_section_row,
    _is_main_section_row,
)
from vvr_etalon_naming import ETALON_VVR_NAMING, VAR_ALIASES, load_etalon_maps

VER_RE = re.compile(r"_v(\d+)\.(\d+)\.xlsx$", re.I)

FORBIDDEN_VARS = frozenset({"xExternalStart"})

FORBIDDEN_TITLE_FRAGMENTS = (
    "Авария П (",
    "Авария П (резервный",
    "Защита автоматического выключателя",
    "Защита вентилятора 1 (QF)",
    "Защита вентилятора 2 (QF)",
    "Включён контактор, вентилятор",
    "Моточасы EM, вентилятор",  # этalon: «Минуты EM»
    "Моточасы EH (старшие разряды)",  # этalon: младшее/старшее слово
)

FAN_VAR_PREFIXES = (
    "xStatusQF_Fan",
    "xStatusQFFan",
    "xStatusKM",
    "xStatusTK",
    "xStatusDPD",
    "xStatusDamp",
    "xSwFanChoice",
    "xSWFanChoice",
    "xAlarmFan",
    "xAlarmQF_Fan",
    "xFan",
    "wEH0",
    "wEM0",
)


def _norm_var(var: str) -> str:
    return VAR_ALIASES.get(var.strip(), var.strip())


def _section_header_issues(ws: Worksheet, *, merge_hi: int, is_section) -> list[str]:
    issues: list[str] = []
    for r in range(1, ws.max_row + 1):
        if not is_section(ws, r):
            continue
        title = ws.cell(r, 1).value
        merges = [m for m in ws.merged_cells.ranges if m.min_row == r]
        if len(merges) != 1:
            issues.append(f"r{r} «{title}»: merge={len(merges)} (ожидается 1 A:{merge_hi})")
            continue
        m = merges[0]
        if m.min_col != 1 or m.max_col != merge_hi:
            issues.append(f"r{r} «{title}»: merge {m} != A:{merge_hi}")
        al = ws.cell(r, 1).alignment.horizontal
        if al != "center":
            issues.append(f"r{r} «{title}»: align={al!r} (ожидается center)")
    return issues


def validate_vvr_workbook(wb, *, etalon_path: Path | None = None) -> list[str]:
    """Список проблем; пустой список = OK."""
    issues: list[str] = []
    main = wb[wb.sheetnames[0]]
    by_var, by_mw = load_etalon_maps(str(etalon_path or ETALON_VVR_NAMING))

    issues.extend(_section_header_issues(main, merge_hi=8, is_section=_is_main_section_row))
    if "АСДУ" in wb.sheetnames:
        issues.extend(
            _section_header_issues(wb["АСДУ"], merge_hi=6, is_section=_is_asdu_section_row)
        )

    for r in range(1, main.max_row + 1):
        title = main.cell(r, 2).value
        var = main.cell(r, 3).value
        if not isinstance(title, str):
            continue
        for frag in FORBIDDEN_TITLE_FRAGMENTS:
            if frag in title:
                issues.append(f"main r{r}: запрещённый текст «{frag}» в «{title}»")
        if not isinstance(var, str):
            continue
        var_s = var.strip()
        if var_s in FORBIDDEN_VARS:
            issues.append(f"main r{r}: запрещённое имя var «{var_s}» → нужен xStartStop")
        if not any(var.startswith(p) or _norm_var(var).startswith(p.rstrip("0")) for p in FAN_VAR_PREFIXES):
            if not any(k in var for k in ("Fan", "QF_Fan", "QFFan", "SwFan", "wEH", "wEM")):
                continue
        canon = _norm_var(var)
        mw_cell = main.cell(r, 6).value
        mw_key = (
            str(mw_cell).strip().upper()
            if isinstance(mw_cell, str) and str(mw_cell).strip().upper().startswith("%MW")
            else None
        )
        expected: tuple[str, str] | None = None
        if mw_key and mw_key in by_mw:
            expected = by_mw[mw_key]
        elif canon in by_var:
            expected = (by_var[canon][0], canon)
        if expected and title.strip() != expected[0]:
            issues.append(
                f"main r{r} {canon}: «{title}» != этalon «{expected[0]}»"
            )
        if expected and canon != var.strip() and expected[1] != var.strip():
            if canon == expected[1]:
                issues.append(f"main r{r}: var «{var}» → нужен «{canon}»")

    a1 = main["A1"].value
    if a1:
        lines = [ln for ln in str(a1).split("\n") if ln.strip()]
        if len(lines) != 2:
            issues.append(f"main A1: {len(lines)} строк (ожидается 2: система + объект)")

    if "АСДУ" in wb.sheetnames:
        asdu = wb["АСДУ"]
        a1a = asdu["A1"].value
        if a1a:
            lines = [ln for ln in str(a1a).split("\n") if ln.strip()]
            if len(lines) != 3:
                issues.append(f"ASDU A1: {len(lines)} строк (ожидается 3: система + АСДУ + объект)")

    return issues


def validate_vvr_file(path: Path, **kwargs) -> list[str]:
    wb = openpyxl.load_workbook(path, data_only=True)
    issues = validate_vvr_workbook(wb, **kwargs)
    wb.close()
    return issues
