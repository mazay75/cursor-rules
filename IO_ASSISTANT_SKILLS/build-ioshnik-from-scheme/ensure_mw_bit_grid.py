# -*- coding: utf-8 -*-
"""Сетка бит %MWx.0…%MWx.15 и канонический порядок строк в Статусах/Авариях."""
from __future__ import annotations

import re
from copy import copy

from openpyxl.cell.cell import MergedCell
from openpyxl.worksheet.worksheet import Worksheet

MW_BIT = re.compile(r"^%MW(\d+)\.(\d+)$", re.I)
MW_WORD = re.compile(r"^%MW(\d+)$", re.I)

BIT_GRID_BY_SECTION: dict[str, tuple[int, ...]] = {
    "СТАТУСЫ": (0, 1, 2),
    "АВАРИИ": (4, 5),
}


def _section_bounds(ws: Worksheet, section: str) -> tuple[int, int] | None:
    start = None
    for r in range(1, ws.max_row + 1):
        if ws.cell(r, 1).value == section:
            start = r + 1
            continue
        if start and ws.cell(r, 1).value in (
            "СТАТУСЫ",
            "АВАРИИ",
            "УСТАВКИ",
            "КОМАНДЫ",
            "ВХОДЫ",
            "ВЫХОДЫ",
        ):
            return start, r - 1
    if start:
        return start, ws.max_row
    return None


def _norm_mw(val) -> str | None:
    if not val or not isinstance(val, str):
        return None
    s = val.strip().upper()
    return s if s.startswith("%MW") else None


def _mw_sort_key(addr: str, bit_words: tuple[int, ...]) -> tuple:
    m = MW_BIT.match(addr)
    if m:
        w, b = int(m.group(1)), int(m.group(2))
        tier = 0 if w in bit_words else 1
        return (tier, w, b)
    m = MW_WORD.match(addr)
    if m:
        return (2, int(m.group(1)), 0)
    return (9, 0, 0)


def _unmerge_band(ws: Worksheet, r_lo: int, r_hi: int) -> None:
    for merged in list(ws.merged_cells.ranges):
        if merged.max_row >= r_lo and merged.min_row <= r_hi:
            try:
                ws.unmerge_cells(str(merged))
            except KeyError:
                pass


def _snapshot_row(ws: Worksheet, row: int, c_hi: int = 8) -> list:
    out = []
    for c in range(1, c_hi + 1):
        cell = ws.cell(row, c)
        if isinstance(cell, MergedCell):
            out.append(None)
            continue
        out.append(
            {
                "value": cell.value,
                "font": copy(cell.font) if cell.font else None,
                "alignment": copy(cell.alignment) if cell.alignment else None,
                "border": copy(cell.border) if cell.border else None,
                "fill": copy(cell.fill) if cell.fill else None,
            }
        )
    return out


def _restore_row(ws: Worksheet, row: int, snap: list) -> None:
    _unmerge_band(ws, row, row)
    for c, data in enumerate(snap, start=1):
        if data is None:
            continue
        cell = ws.cell(row, c)
        if isinstance(cell, MergedCell):
            continue
        cell.value = data["value"]
        if data["font"]:
            cell.font = data["font"]
        if data["alignment"]:
            cell.alignment = data["alignment"]
        if data["border"]:
            cell.border = data["border"]
        if data["fill"]:
            cell.fill = data["fill"]


def _row_has_signal(snap: list) -> bool:
    if len(snap) < 3:
        return False
    for idx in (1, 2):
        d = snap[idx]
        if d and d.get("value"):
            return True
    return False


def _is_section_data_row(ws: Worksheet, row: int) -> bool:
    a = ws.cell(row, 1).value
    if _norm_mw(ws.cell(row, 6).value):
        return True
    if isinstance(a, (int, float)):
        return True
    return False


def _dedupe_snapshots(
    rows: list[tuple[str, list]],
    bit_words: tuple[int, ...],
) -> list[tuple[str, list]]:
    best: dict[str, list] = {}
    for mw, snap in rows:
        if mw not in best:
            best[mw] = snap
        elif _row_has_signal(snap) and not _row_has_signal(best[mw]):
            best[mw] = snap
    return sorted(best.items(), key=lambda x: _mw_sort_key(x[0], bit_words))


def _collect_section_snapshots(
    ws: Worksheet, lo: int, hi: int
) -> list[tuple[str, list]]:
    out: list[tuple[str, list]] = []
    for r in range(lo, hi + 1):
        mw = _norm_mw(ws.cell(r, 6).value)
        if mw:
            out.append((mw, _snapshot_row(ws, r)))
    return out


def _blank_bit_snap(template: list, mw: str) -> list:
    snap = _snapshot_row_from_template(template)
    if len(snap) > 5 and snap[5]:
        snap[5]["value"] = mw
    if len(snap) > 6 and snap[6]:
        snap[6]["value"] = "R"
    for idx in (1, 2):
        if len(snap) > idx and snap[idx]:
            snap[idx]["value"] = None
    return snap


def _snapshot_row_from_template(template: list) -> list:
    out = []
    for d in template:
        if d is None:
            out.append(None)
            continue
        out.append(
            {
                "value": d["value"],
                "font": copy(d["font"]) if d["font"] else None,
                "alignment": copy(d["alignment"]) if d["alignment"] else None,
                "border": copy(d["border"]) if d["border"] else None,
                "fill": copy(d["fill"]) if d["fill"] else None,
            }
        )
    return out


def _is_empty_row(ws: Worksheet, row: int, c_hi: int = 8) -> bool:
    for c in range(1, c_hi + 1):
        if ws.cell(row, c).value is not None:
            return False
    return True


def _next_section_row(ws: Worksheet, after: int) -> int | None:
    markers = ("СТАТУСЫ", "АВАРИИ", "УСТАВКИ", "КОМАНДЫ", "ВХОДЫ", "ВЫХОДЫ")
    for r in range(after + 1, ws.max_row + 1):
        a = ws.cell(r, 1).value
        if a in markers and ws.cell(r, 2).value is None:
            return r
    return None


def _trim_empty_rows_before_next_section(ws: Worksheet, last_data_row: int) -> int:
    nxt = _next_section_row(ws, last_data_row)
    if not nxt:
        return 0
    removed = 0
    for r in range(nxt - 1, last_data_row, -1):
        if _is_empty_row(ws, r):
            ws.delete_rows(r, 1)
            removed += 1
        else:
            break
    return removed


def rebuild_mw_section(ws: Worksheet, section: str, bit_words: tuple[int, ...]) -> int:
    """
    Дедупликация по адресу %MW, канонический порядок, удаление пустых строк.
    Битовые слова bit_words (.0…15) → затем целые слова (%MW30…).
    """
    bounds = _section_bounds(ws, section)
    if not bounds:
        return 0
    lo, hi = bounds
    raw = _collect_section_snapshots(ws, lo, hi)
    if not raw:
        return 0

    ordered = _dedupe_snapshots(raw, bit_words)
    template = ordered[0][1]

    by_mw = dict(ordered)
    for word in bit_words:
        for bit in range(16):
            mw = f"%MW{word}.{bit}"
            if mw not in by_mw:
                by_mw[mw] = _blank_bit_snap(template, mw)

    final = sorted(by_mw.items(), key=lambda x: _mw_sort_key(x[0], bit_words))

    _unmerge_band(ws, lo, hi)
    for r in range(hi, lo - 1, -1):
        if _is_section_data_row(ws, r):
            ws.delete_rows(r, 1)

    ws.insert_rows(lo, len(final))
    for i, (_, snap) in enumerate(final):
        _restore_row(ws, lo + i, snap)
    _trim_empty_rows_before_next_section(ws, lo + len(final) - 1)
    return len(final)


def ensure_mw_bit_grid_simple(main: Worksheet) -> int:
    """Идемпотентно: полная сетка 0…15 и порядок MW в Статусах/Авариях."""
    n = 0
    for section, words in BIT_GRID_BY_SECTION.items():
        n += rebuild_mw_section(main, section, words)
    return n
