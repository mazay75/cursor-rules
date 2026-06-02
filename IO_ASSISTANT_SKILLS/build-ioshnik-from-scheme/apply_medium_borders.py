# -*- coding: utf-8 -*-
"""Правило жирных (medium) границ в ИОшнике — канон v2.8 build-ioshnik-from-scheme."""
from __future__ import annotations

import re

from openpyxl.styles import Border, Side
from openpyxl.worksheet.worksheet import Worksheet

THIN = Side(style="thin")
MEDIUM = Side(style="medium")

MW_BIT = re.compile(r"^%MW(\d+)\.(\d+)$", re.I)
MW_WORD = re.compile(r"^%MW(\d+)$", re.I)

MW_BIT_SECTIONS = frozenset({"СТАТУСЫ", "АВАРИИ", "ПАРАМЕТРЫ"})
IO_SECTIONS = frozenset({"ВХОДЫ", "ВЫХОДЫ"})


def _norm_section(val: str | None) -> str | None:
    if not val or not isinstance(val, str):
        return None
    s = val.strip().upper()
    if s in ("ВХОДЫ", "ВЫХОДЫ", "СТАТУСЫ", "АВАРИИ", "УСТАВКИ", "КОМАНДЫ", "ПАРАМЕТРЫ"):
        return s
    return None


def _is_section_row(ws: Worksheet, row: int) -> str | None:
    a = ws.cell(row, 1).value
    if ws.cell(row, 2).value is not None:
        return None
    return _norm_section(a if isinstance(a, str) else None)


def _is_data_row(ws: Worksheet, row: int) -> bool:
    return isinstance(ws.cell(row, 1).value, (int, float))


def _parse_mw(addr) -> tuple[int, int | None] | None:
    if not isinstance(addr, str):
        return None
    s = addr.strip()
    m = MW_BIT.match(s)
    if m:
        return int(m.group(1)), int(m.group(2))
    m = MW_WORD.match(s)
    if m:
        return int(m.group(1)), None
    return None


def _set_medium_top(ws: Worksheet, row: int, c_lo: int = 1, c_hi: int = 8) -> None:
    for c in range(c_lo, c_hi + 1):
        cell = ws.cell(row, c)
        b = cell.border
        left = b.left if b.left and b.left.style else THIN
        right = b.right if b.right and b.right.style else THIN
        bottom = b.bottom if b.bottom and b.bottom.style else THIN
        cell.border = Border(left=left, right=right, top=MEDIUM, bottom=bottom)


def _set_medium_bottom(ws: Worksheet, row: int, c_lo: int = 1, c_hi: int = 8) -> None:
    for c in range(c_lo, c_hi + 1):
        cell = ws.cell(row, c)
        b = cell.border
        left = b.left if b.left and b.left.style else THIN
        right = b.right if b.right and b.right.style else THIN
        top = b.top if b.top and b.top.style else THIN
        cell.border = Border(left=left, right=right, top=top, bottom=MEDIUM)


def _strip_medium_horizontal(ws: Worksheet, row: int, c_lo: int, c_hi: int) -> None:
    """Слово целиком (%MWx без .y) — только thin; жирные линии не ставить."""
    for c in range(c_lo, c_hi + 1):
        cell = ws.cell(row, c)
        b = cell.border
        left = b.left if b.left and b.left.style else THIN
        right = b.right if b.right and b.right.style else THIN
        top_style = b.top.style if b.top else None
        bottom_style = b.bottom.style if b.bottom else None
        top = THIN if top_style in (None, "medium") else b.top
        bottom = THIN if bottom_style in (None, "medium") else b.bottom
        cell.border = Border(left=left, right=right, top=top, bottom=bottom)


def _reset_mw_bit_row_borders(ws: Worksheet, row: int, c_lo: int, c_hi: int) -> None:
    """Сброс medium top/bottom на битовой строке перед пересчётом."""
    for c in range(c_lo, c_hi + 1):
        cell = ws.cell(row, c)
        b = cell.border
        left = b.left if b.left and b.left.style else THIN
        right = b.right if b.right and b.right.style else THIN
        top = THIN if (not b.top or b.top.style in (None, "medium")) else b.top
        bottom = THIN if (not b.bottom or b.bottom.style in (None, "medium")) else b.bottom
        cell.border = Border(left=left, right=right, top=top, bottom=bottom)


def _collect_data_rows(ws: Worksheet, scada_col: int) -> list[tuple[int, str, object, tuple[int, int | None] | None]]:
    rows: list[tuple[int, str, object, tuple[int, int | None] | None]] = []
    section: str | None = None
    for r in range(1, ws.max_row + 1):
        sec = _is_section_row(ws, r)
        if sec:
            section = sec
            continue
        if not section or not _is_data_row(ws, r):
            continue
        mod = ws.cell(r, 4).value if section in IO_SECTIONS else None
        mw = _parse_mw(ws.cell(r, scada_col).value) if section in MW_BIT_SECTIONS else None
        rows.append((r, section, mod, mw))
    return rows


def apply_medium_borders(
    ws: Worksheet,
    last_col: int = 8,
    *,
    scada_col: int = 6,
) -> list[str]:
    """Medium: модули I/O; начало/конец MW-слов только при битовой раскладке (%MWx.y)."""
    applied: list[str] = []
    rows = _collect_data_rows(ws, scada_col)

    for i, (r, section, mod, mw) in enumerate(rows):
        if section in IO_SECTIONS and mod:
            prev_mod = rows[i - 1][2] if i > 0 and rows[i - 1][1] == section else None
            next_mod = rows[i + 1][2] if i + 1 < len(rows) and rows[i + 1][1] == section else None
            if prev_mod and mod != prev_mod:
                _set_medium_top(ws, r, 1, last_col)
                applied.append(f"r{r} module {prev_mod}->{mod}")
            if next_mod is None or mod != next_mod:
                _set_medium_bottom(ws, r, 1, last_col)
                applied.append(f"r{r} module {mod} end")

        if section not in MW_BIT_SECTIONS:
            continue

        if mw is None or mw[1] is None:
            _strip_medium_horizontal(ws, r, 1, last_col)
            continue

        word, bit = mw
        _reset_mw_bit_row_borders(ws, r, 1, last_col)
        prev_mw = rows[i - 1][3] if i > 0 and rows[i - 1][1] == section else None
        next_mw = rows[i + 1][3] if i + 1 < len(rows) and rows[i + 1][1] == section else None

        if bit == 0 or prev_mw is None or prev_mw[0] != word or prev_mw[1] is None:
            _set_medium_top(ws, r, 1, last_col)
            applied.append(f"r{r} %MW{word}.{bit} start")

        end_word = bit == 15
        if not end_word and next_mw is not None and next_mw[1] is not None:
            end_word = next_mw[0] != word
        elif next_mw is None or next_mw[1] is None:
            end_word = True
        if end_word:
            _set_medium_bottom(ws, r, 1, last_col)
            applied.append(f"r{r} %MW{word}.{bit} end")

    return applied


def scan_border_issues(
    ws: Worksheet,
    last_col: int = 8,
    *,
    scada_col: int = 6,
) -> list[str]:
    """Проверка обязательных medium-top/bottom."""
    issues: list[str] = []
    rows = _collect_data_rows(ws, scada_col)

    for i, (r, section, mod, mw) in enumerate(rows):
        top = ws.cell(r, 1).border.top.style
        bottom = ws.cell(r, 1).border.bottom.style

        if section in IO_SECTIONS and mod:
            prev_mod = rows[i - 1][2] if i > 0 and rows[i - 1][1] == section else None
            next_mod = rows[i + 1][2] if i + 1 < len(rows) and rows[i + 1][1] == section else None
            if prev_mod and mod != prev_mod and top != "medium":
                issues.append(f"r{r} module {prev_mod}->{mod} missing medium-top")
            if (next_mod is None or mod != next_mod) and bottom != "medium":
                issues.append(f"r{r} module {mod} missing medium-bottom")

        if section not in MW_BIT_SECTIONS:
            continue

        if mw is None or mw[1] is None:
            if top == "medium" or bottom == "medium":
                issues.append(f"r{r} %MW{mw[0] if mw else '?'} whole-word must not have medium")
            continue

        word, bit = mw
        prev_mw = rows[i - 1][3] if i > 0 and rows[i - 1][1] == section else None
        next_mw = rows[i + 1][3] if i + 1 < len(rows) and rows[i + 1][1] == section else None

        need_top = bit == 0 or prev_mw is None or prev_mw[0] != word or prev_mw[1] is None
        if need_top and top != "medium":
            issues.append(f"r{r} %MW{word}.{bit} missing medium-top")

        need_bottom = bit == 15
        if not need_bottom and next_mw is not None and next_mw[1] is not None:
            need_bottom = next_mw[0] != word
        elif next_mw is None or next_mw[1] is None:
            need_bottom = True
        if need_bottom and bottom != "medium":
            issues.append(f"r{r} %MW{word}.{bit} missing medium-bottom")
        if not need_bottom and bottom == "medium":
            issues.append(f"r{r} %MW{word}.{bit} spurious medium-bottom")

    return issues
