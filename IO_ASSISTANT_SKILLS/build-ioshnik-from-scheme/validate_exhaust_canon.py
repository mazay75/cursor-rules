# -*- coding: utf-8 -*-
"""Validate ИОшника вытяжки по канону Сводка v1.1."""
from __future__ import annotations

from pathlib import Path

import openpyxl

from leningrad_exhaust_canon import (
    FC_ONLY_MW,
    FC_VARS,
    LEGACY_VAR,
    _norm_mw,
    _norm_var,
    apply_exhaust_canon,
    build_resolved_map,
    detect_context,
    load_canon_rows,
    resolved_canon_xlsx,
)

FORBIDDEN_LEGACY = frozenset(LEGACY_VAR.keys()) | frozenset(
    {
        "xRemote",
        "xBlockStatus",
        "xPDU_Start_Stop",
        "xAlarm_Stop",
        "wEH0",
        "wEH1",
        "wEM0",
        "xAlarmFC",
    }
)


def validate_exhaust_canon_workbook(wb, *, canon_path: Path | None = None) -> list[str]:
    issues: list[str] = []
    main = wb[wb.sheetnames[0]]
    ctx = detect_context(main)
    resolved = build_resolved_map(ctx, canon_path)
    _, by_var = load_canon_rows(str(resolved_canon_xlsx(canon_path)))

    for r in range(1, main.max_row + 1):
        var = main.cell(r, 3).value
        title = main.cell(r, 2).value
        mw = _norm_mw(main.cell(r, 6).value)

        if isinstance(var, str):
            v = var.strip()
            if v in FORBIDDEN_LEGACY:
                issues.append(f"main r{r}: устаревшее имя «{v}»")
            if mw and mw in resolved:
                exp_var, exp_title = resolved[mw]
                if v != exp_var:
                    issues.append(f"main r{r} {mw}: var «{v}» != «{exp_var}»")
                if (title or "") != exp_title:
                    issues.append(
                        f"main r{r} {mw}: «{title}» != «{exp_title}»"
                    )
            elif v in by_var and mw:
                exp_title, exp_mw = by_var[v]
                if mw != exp_mw:
                    issues.append(f"main r{r} {v}: MW {mw} != канон {exp_mw}")

    if not ctx.has_fc:
        for r in range(1, main.max_row + 1):
            var = main.cell(r, 3).value
            mw = _norm_mw(main.cell(r, 6).value)
            if isinstance(var, str) and _norm_var(var.strip()) in FC_VARS:
                issues.append(f"main r{r}: ПЧ нет на схеме, но var «{var.strip()}»")
            if mw in FC_ONLY_MW and main.cell(r, 3).value:
                issues.append(f"main r{r} {mw}: ПЧ нет на схеме, но заполнен var")

    return issues


def validate_exhaust_canon_file(path: Path, **kwargs) -> list[str]:
    wb = openpyxl.load_workbook(path, data_only=True)
    issues = validate_exhaust_canon_workbook(wb, **kwargs)
    wb.close()
    return issues
