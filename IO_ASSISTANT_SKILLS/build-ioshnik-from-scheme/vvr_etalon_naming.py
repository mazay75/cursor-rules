# -*- coding: utf-8 -*-
"""Наименования ВВр dual-fan — только из ручного эталона ШСАУ-В6и_В6ир v2.10."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import openpyxl
from openpyxl.worksheet.worksheet import Worksheet

ETALON_VVR_NAMING = Path(
    r"E:/CURSOR/WORK_CURSOR/ОБЪЕКТЫ/Ленинградский вокзал"
    r"/СИСТЕМЫ/вентиляция/историческая часть/тип ВВр/ШСАУ-В6и_В6ир/ИОшники"
    r"/перечень сигналов ШСАУ-В6и_В6ир_v2.10.xlsx"
)

# Устаревшие имена из PDF/черновиков → канон (см. validate FORBIDDEN_VARS).
VAR_ALIASES: dict[str, str] = {
    "xStatusQFFan1": "xStatusQF_Fan1",
    "xStatusQFFan2": "xStatusQF_Fan2",
    "xSWFanChoice": "xSwFanChoice",
    "xExternalStart": "xStartStop",  # legacy PDF only; не использовать в новых файлах
}


def _norm_var(var: str | None) -> str | None:
    if not var or not isinstance(var, str):
        return None
    v = var.strip()
    return VAR_ALIASES.get(v, v)


@lru_cache(maxsize=1)
def load_etalon_maps(
    etalon_path: str = str(ETALON_VVR_NAMING),
) -> tuple[dict[str, tuple[str, str | None]], dict[str, tuple[str, str]]]:
    """by_var: var → (title, mw); by_mw: mw → (title, var)."""
    fp = Path(etalon_path)
    if not fp.is_file():
        raise FileNotFoundError(f"эталон наименований ВВр не найден: {fp}")
    wb = openpyxl.load_workbook(fp, data_only=True)
    ws = wb[wb.sheetnames[0]]
    by_var: dict[str, tuple[str, str | None]] = {}
    by_mw: dict[str, tuple[str, str]] = {}
    for r in range(1, ws.max_row + 1):
        title = ws.cell(r, 2).value
        var = ws.cell(r, 3).value
        mw = ws.cell(r, 6).value
        if not var or not title:
            continue
        var_s = _norm_var(str(var).strip())
        title_s = str(title).strip()
        mw_s = str(mw).strip().upper() if isinstance(mw, str) and mw.strip().startswith("%MW") else None
        by_var[var_s] = (title_s, mw_s)
        if mw_s:
            by_mw[mw_s] = (title_s, var_s)
    wb.close()
    return by_var, by_mw


def apply_vvr_etalon_naming(
    main: Worksheet,
    etalon_path: Path | None = None,
) -> dict[str, int]:
    """Подтянуть наименования (и канон. имя var) по эталону v2.10 на всём основном листе."""
    path = str(etalon_path or ETALON_VVR_NAMING)
    by_var, by_mw = load_etalon_maps(path)
    stats = {"titles": 0, "vars": 0}

    for r in range(1, main.max_row + 1):
        raw_var = main.cell(r, 3).value
        if not raw_var or not isinstance(raw_var, str):
            continue
        raw_var = raw_var.strip()
        canon = _norm_var(raw_var)
        mw_cell = main.cell(r, 6).value
        mw_key = (
            str(mw_cell).strip().upper()
            if isinstance(mw_cell, str) and mw_cell.strip().upper().startswith("%MW")
            else None
        )

        etalon_title: str | None = None
        etalon_var: str | None = None
        if mw_key and mw_key in by_mw:
            etalon_title, etalon_var = by_mw[mw_key]
        elif canon in by_var:
            etalon_title, _ = by_var[canon]
            etalon_var = canon

        if not etalon_title:
            continue
        if main.cell(r, 2).value != etalon_title:
            main.cell(r, 2).value = etalon_title
            stats["titles"] += 1
        if etalon_var and raw_var != etalon_var:
            main.cell(r, 3).value = etalon_var
            stats["vars"] += 1

    return stats


def etalon_mw_rows(
    *,
    with_damper: bool,
    etalon_path: Path | None = None,
) -> tuple[list[tuple[str, str, str]], list[tuple[str, str, str]]]:
    """Списки (mw, title, var) для patch dual-fan — из эталона, не из головы."""
    _, by_mw = load_etalon_maps(str(etalon_path or ETALON_VVR_NAMING))
    status_mws = [
        "%MW0.11",
        "%MW1.0",
        "%MW1.1",
        "%MW1.2",
        "%MW1.3",
        "%MW1.5",
        "%MW1.6",
        "%MW1.7",
        "%MW1.8",
        "%MW30",
        "%MW31",
        "%MW32",
        "%MW33",
        "%MW34",
        "%MW35",
    ]
    if with_damper:
        status_mws[5:5] = ["%MW1.4", "%MW1.9"]
    status = [(mw, by_mw[mw][0], by_mw[mw][1]) for mw in status_mws if mw in by_mw]

    alarm_mws = [
        "%MW4.5",
        "%MW4.6",
        "%MW4.7",
        "%MW4.8",
        "%MW4.12",
        "%MW5.0",
        "%MW5.1",
        "%MW5.2",
        "%MW5.3",
        "%MW5.6",
    ]
    if with_damper:
        alarm_mws[4:4] = ["%MW4.10", "%MW5.5"]
    alarm = [(mw, by_mw[mw][0], by_mw[mw][1]) for mw in alarm_mws if mw in by_mw]
    return status, alarm
