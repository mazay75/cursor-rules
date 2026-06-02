# -*- coding: utf-8 -*-
"""Единое оформление строк данных ИОшника — этalon ШСАУ-В1и v4.2."""
from __future__ import annotations

from openpyxl.cell.cell import MergedCell
from openpyxl.styles import Alignment, Font
from openpyxl.worksheet.worksheet import Worksheet

DATA_FONT = Font(name="Arial", size=9)
DEFAULT_DATA_ROW_HEIGHT = 15.75

ALIGN_NUM = Alignment(horizontal="center", vertical="center")
ALIGN_NAME = Alignment(horizontal="left", vertical="center")
ALIGN_CENTER = Alignment(horizontal="center", vertical="center")
ALIGN_REMARK = Alignment(horizontal="left", vertical="top", wrap_text=True)

SECTION_MARKERS = frozenset(
    {"ВХОДЫ", "ВЫХОДЫ", "СТАТУСЫ", "АВАРИИ", "УСТАВКИ", "КОМАНДЫ"}
)


def _is_section_row(ws: Worksheet, row: int) -> bool:
    a = ws.cell(row, 1).value
    return isinstance(a, str) and a.upper() in SECTION_MARKERS and ws.cell(row, 2).value is None


def _is_data_row(ws: Worksheet, row: int) -> bool:
    return isinstance(ws.cell(row, 1).value, (int, float))


def _style_cell(cell, font: Font, alignment: Alignment) -> None:
    if isinstance(cell, MergedCell):
        return
    cell.font = font
    cell.alignment = alignment


def apply_main_data_row_styles(ws: Worksheet, last_col: int = 8) -> int:
    """
    Основной лист — строки данных (№ п/п в A):
    B слева; C, D, E, F, G по центру; H слева только если есть текст.
    Шрифт Arial 9.
    """
    n = 0
    for r in range(1, ws.max_row + 1):
        if _is_section_row(ws, r):
            continue
        if not _is_data_row(ws, r):
            continue
        n += 1
        _style_cell(ws.cell(r, 1), DATA_FONT, ALIGN_NUM)
        _style_cell(ws.cell(r, 2), DATA_FONT, ALIGN_NAME)
        for c in (3, 4, 5, 6, 7):
            _style_cell(ws.cell(r, c), DATA_FONT, ALIGN_CENTER)
        h = ws.cell(r, 8)
        remark = h.value
        if remark and str(remark).strip():
            _style_cell(h, DATA_FONT, ALIGN_REMARK)
        else:
            _style_cell(h, DATA_FONT, ALIGN_CENTER)
        if ws.row_dimensions[r].height is None or ws.row_dimensions[r].height > DEFAULT_DATA_ROW_HEIGHT * 2:
            if not (remark and str(remark).strip()):
                ws.row_dimensions[r].height = DEFAULT_DATA_ROW_HEIGHT
    return n


def apply_asdu_data_row_styles(ws: Worksheet, last_col: int = 6) -> int:
    """Лист АСДУ: B слева; C, D, E, F по центру; Arial 9."""
    n = 0
    for r in range(1, ws.max_row + 1):
        if _is_section_row(ws, r):
            continue
        if not _is_data_row(ws, r):
            continue
        n += 1
        _style_cell(ws.cell(r, 1), DATA_FONT, ALIGN_NUM)
        _style_cell(ws.cell(r, 2), DATA_FONT, ALIGN_NAME)
        for c in range(3, last_col + 1):
            _style_cell(ws.cell(r, c), DATA_FONT, ALIGN_CENTER)
    return n
