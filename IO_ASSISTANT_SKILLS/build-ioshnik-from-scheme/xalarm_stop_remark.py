# -*- coding: utf-8 -*-
"""xAlarmStop на DI: жёлтая подсветка, примечание с переносом текста и высотой строки."""
from __future__ import annotations

import math
import re

from openpyxl.cell.cell import MergedCell
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

ALARM_STOP_REMARK = (
    "На схеме — «Резерв +24 В»; в перечне — «Аварийный стоп» "
    "(как на вытяжках типа В). На объекте сверить при ПНР."
)
from apply_main_data_styles import DATA_FONT

ALARM_STOP_VARS = frozenset({"xAlarmStop", "xAlarm_Stop"})
FILL_ATTENTION = PatternFill("solid", fgColor="FFEB9C")
REMARK_COL = 8
DEFAULT_DATA_ROW_HEIGHT = 15.75
LINE_HEIGHT_PT = 15.75
DI_ADDR = re.compile(r"^DI\d+$", re.I)


def _col_chars_per_line(ws: Worksheet, col: int) -> float:
    letter = get_column_letter(col)
    width = ws.column_dimensions[letter].width
    if not width or width <= 0:
        width = 40.0 if col == REMARK_COL else 8.43
    return max(1.0, width * 0.95)


def _wrapped_line_count(text: str, chars_per_line: float) -> int:
    if not text:
        return 1
    total = 0
    for part in str(text).split("\n"):
        part = part.strip() or ""
        total = max(total, max(1, math.ceil(len(part) / chars_per_line)))
    return total


def fit_remark_row_height(ws: Worksheet, row: int, text: str, col: int = REMARK_COL) -> float:
    """Высота строки под перенос текста в «Примечание» (как fit_asdu_data_row для АСДУ)."""
    lines = _wrapped_line_count(text, _col_chars_per_line(ws, col))
    height = max(DEFAULT_DATA_ROW_HEIGHT, lines * LINE_HEIGHT_PT)
    ws.row_dimensions[row].height = height
    return height


def _is_di_input_row(ws: Worksheet, row: int) -> bool:
    addr = ws.cell(row, 5).value
    return isinstance(addr, str) and bool(DI_ADDR.match(addr.strip()))


def apply_xalarm_stop_remark(ws: Worksheet) -> dict:
    """
    Жёлтый фон на всех строках xAlarmStop (Входы + Аварии).
    Примечание + wrap + высота — только на строке DI (физический вход).
    """
    di_row: int | None = None
    alarm_rows: list[int] = []

    for r in range(1, ws.max_row + 1):
        var = ws.cell(r, 3).value
        if var not in ALARM_STOP_VARS:
            continue
        alarm_rows.append(r)
        for col in range(1, REMARK_COL + 1):
            cell = ws.cell(r, col)
            if not isinstance(cell, MergedCell):
                cell.fill = FILL_ATTENTION
        if _is_di_input_row(ws, r):
            di_row = r

    height: float | None = None
    if di_row is not None:
        cell = ws.cell(di_row, REMARK_COL)
        if not isinstance(cell, MergedCell):
            cell.value = ALARM_STOP_REMARK
            cell.font = DATA_FONT
            cell.alignment = Alignment(
                horizontal="left",
                vertical="top",
                wrap_text=True,
            )
            height = fit_remark_row_height(ws, di_row, ALARM_STOP_REMARK)

    return {"di_row": di_row, "alarm_rows": alarm_rows, "row_height": height}
