# -*- coding: utf-8 -*-
"""ВВр: дополнить СТАТУСЫ/АВАРИИ сигналами двух вентиляторов (эталон V6i)."""
from __future__ import annotations

import re
from copy import copy

from openpyxl.cell.cell import MergedCell
from openpyxl.worksheet.worksheet import Worksheet

SECTIONS = ("СТАТУСЫ", "АВАРИИ")
MW_ADDR = re.compile(r"^%MW(\d+)(?:\.(\d+))?$", re.I)

from vvr_etalon_naming import etalon_mw_rows

FAN2_IO_VARS = frozenset(
    {
        "xStatusKM2",
        "xStatusTK2",
        "xStatusQFFan2",
        "xStatusQF_Fan2",
        "xStatusDPD2",
        "xFan2",
        "xAlarmFan2",
    }
)

DAMP_IO_VARS = frozenset(
    {"xStatusDamp1", "xStatusDamp2", "xStatusQFDamps", "xDamp1", "xDamp2"}
)


def _section_bounds(ws: Worksheet, section: str) -> tuple[int, int] | None:
    start = None
    for r in range(1, ws.max_row + 1):
        if ws.cell(r, 1).value == section:
            start = r + 1
            continue
        if start and ws.cell(r, 1).value in SECTIONS + ("УСТАВКИ", "КОМАНДЫ"):
            return start, r - 1
    if start:
        return start, ws.max_row
    return None


def _find_row_by_mw(ws: Worksheet, lo: int, hi: int, mw: str) -> int | None:
    for r in range(lo, hi + 1):
        addr = ws.cell(r, 6).value
        if isinstance(addr, str) and addr.strip().upper() == mw.upper():
            return r
    return None


def _has_dual_fan_io(ws: Worksheet) -> bool:
    for r in range(5, 54):
        v = ws.cell(r, 3).value
        if v in FAN2_IO_VARS:
            return True
    return False


def _has_damper_io(ws: Worksheet) -> bool:
    for r in range(5, 54):
        v = ws.cell(r, 3).value
        if v in DAMP_IO_VARS:
            return True
    return False


def _status_has_fan2_mw(ws: Worksheet) -> bool:
    bounds = _section_bounds(ws, "СТАТУСЫ")
    if not bounds:
        return False
    lo, hi = bounds
    for r in range(lo, hi + 1):
        if ws.cell(r, 3).value in ("xStatusKM2", "xStatusQF_Fan2", "xStatusQFFan2"):
            return True
    return False


def _unmerge_row_band(ws: Worksheet, r_lo: int, r_hi: int, c_lo: int = 1, c_hi: int = 8) -> None:
    for merged in list(ws.merged_cells.ranges):
        if merged.max_row >= r_lo and merged.min_row <= r_hi and merged.max_col >= c_lo and merged.min_col <= c_hi:
            try:
                ws.unmerge_cells(str(merged))
            except KeyError:
                pass


def _write_signal_row(ws: Worksheet, row: int, title: str, var: str, mw: str) -> None:
    _unmerge_row_band(ws, row, row)
    ws.cell(row, 2).value = title
    ws.cell(row, 3).value = var
    ws.cell(row, 6).value = mw
    ws.cell(row, 7).value = "R"


def _insert_status_runtime_rows(
    ws: Worksheet, entries: list[tuple[str, str, str]]
) -> int:
    """Вставить строки моточасов вентилятора 2, если адресов нет в секции «Статусы»."""
    bounds = _section_bounds(ws, "СТАТУСЫ")
    if not bounds:
        return 0
    lo, hi = bounds
    missing = [e for e in entries if _find_row_by_mw(ws, lo, hi, e[0]) is None]
    if not missing:
        return 0
    insert_at = hi + 1
    ws.insert_rows(insert_at, amount=len(missing))
    _unmerge_row_band(ws, insert_at, insert_at + len(missing) - 1)
    template_row = _find_row_by_mw(ws, lo, insert_at - 1, "%MW32") or (insert_at - 1)
    for i, (mw, title, var) in enumerate(missing):
        row = insert_at + i
        for c in range(1, 9):
            src = ws.cell(template_row, c)
            dst = ws.cell(row, c)
            if isinstance(dst, MergedCell):
                continue
            if src.font:
                dst.font = copy(src.font)
            if src.alignment:
                dst.alignment = copy(src.alignment)
            if src.border:
                dst.border = copy(src.border)
            if src.fill:
                dst.fill = copy(src.fill)
        _write_signal_row(ws, row, title, var, mw)
    return len(missing)


def _sync_mw_titles(
    main: Worksheet, section: str, rows: list[tuple[str, str, str]]
) -> int:
    bounds = _section_bounds(main, section)
    if not bounds:
        return 0
    lo, hi = bounds
    n = 0
    for mw, title, var in rows:
        row = _find_row_by_mw(main, lo, hi, mw)
        if row and (
            main.cell(row, 2).value != title or main.cell(row, 3).value != var
        ):
            _write_signal_row(main, row, title, var, mw)
            n += 1
    return n


def apply_dual_fan_mw(main: Worksheet) -> dict:
    """Заполнить MW второго вентилятора; вернуть статистику правок."""
    if not _has_dual_fan_io(main):
        return {"skipped": "no_fan2_io"}

    has_damper = _has_damper_io(main)
    status_map, alarm_map = etalon_mw_rows(with_damper=has_damper)
    stats = {"status": 0, "alarm": 0, "inserted_rows": 0, "mw_titles": 0}

    already_ok = _status_has_fan2_mw(main)
    if already_ok:
        stats["mw_titles"] = _sync_mw_titles(main, "СТАТУСЫ", status_map)
        stats["mw_titles"] += _sync_mw_titles(main, "АВАРИИ", alarm_map)
        stats["skipped"] = "already_ok_titles_synced"
        return stats

    sb0 = _section_bounds(main, "СТАТУСЫ")
    ab0 = _section_bounds(main, "АВАРИИ")
    if sb0:
        _unmerge_row_band(main, sb0[0], sb0[1])
    if ab0:
        _unmerge_row_band(main, ab0[0], ab0[1])

    runtime = [(mw, t, v) for mw, t, v in status_map if mw in ("%MW33", "%MW34", "%MW35")]
    stats["inserted_rows"] = _insert_status_runtime_rows(main, runtime)

    sb = _section_bounds(main, "СТАТУСЫ")
    if sb:
        lo, hi = sb
        for mw, title, var in status_map:
            row = _find_row_by_mw(main, lo, hi, mw)
            if row:
                _write_signal_row(main, row, title, var, mw)
                stats["status"] += 1

    ab = _section_bounds(main, "АВАРИИ")
    if ab:
        lo, hi = ab
        for mw, title, var in alarm_map:
            row = _find_row_by_mw(main, lo, hi, mw)
            if row:
                _write_signal_row(main, row, title, var, mw)
                stats["alarm"] += 1

    stats["mw_titles"] = _sync_mw_titles(main, "СТАТУСЫ", status_map)
    stats["mw_titles"] += _sync_mw_titles(main, "АВАРИИ", alarm_map)
    return stats


def apply_dual_fan_mw_workbook(wb) -> dict:
    main = wb[wb.sheetnames[0]]
    return apply_dual_fan_mw(main)
