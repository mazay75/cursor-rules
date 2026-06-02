# -*- coding: utf-8 -*-
"""Сквозная нумерация колонки «№ п/п» (A) на основном листе ИОшника."""
from __future__ import annotations

import re

from openpyxl.cell.cell import MergedCell
from openpyxl.worksheet.worksheet import Worksheet

SECTION_TITLES = frozenset(
    {
        "ВХОДЫ",
        "ВЫХОДЫ",
        "СТАТУСЫ",
        "АВАРИИ",
        "УСТАВКИ",
        "КОМАНДЫ",
        "Входы",
        "Выходы",
        "Статусы",
        "Аварии",
        "Уставки",
        "Команды",
    }
)

MW_ADDR = re.compile(r"^%MW[\d.]+\.?\d*$", re.I)


def is_section_header(ws: Worksheet, row: int) -> bool:
    for col in (1, 2):
        val = ws.cell(row, col).value
        if val and str(val).strip() in SECTION_TITLES:
            return True
    return False


def is_numbered_row(ws: Worksheet, row: int) -> bool:
    """Строка таблицы, которой нужен № п/п."""
    if row <= 3 or is_section_header(ws, row):
        return False
    for col in range(2, 9):
        cell = ws.cell(row, col)
        if isinstance(cell, MergedCell):
            continue
        val = cell.value
        if val is not None and str(val).strip():
            return True
    addr = ws.cell(row, 6).value
    if isinstance(addr, str) and MW_ADDR.match(addr.strip()):
        return True
    return False


def renumber_column_a(ws: Worksheet, first_row: int = 4) -> int:
    """Проставить сквозные номера 1…N всем строкам данных; вернуть N."""
    n = 1
    for row in range(first_row, ws.max_row + 1):
        if is_numbered_row(ws, row):
            ws.cell(row, 1).value = n
            n += 1
        elif not is_section_header(ws, row):
            cell = ws.cell(row, 1)
            if not isinstance(cell, MergedCell):
                cell.value = None
    return n - 1


def scan_column_a_gaps(ws: Worksheet, first_row: int = 4) -> list[tuple[int, str | None, str | None]]:
    """Строки с данными в B/C/F, но без номера в A."""
    gaps: list[tuple[int, str | None, str | None]] = []
    for row in range(first_row, ws.max_row + 1):
        if not is_numbered_row(ws, row):
            continue
        a = ws.cell(row, 1).value
        if a is None or str(a).strip() == "":
            gaps.append((row, ws.cell(row, 2).value, ws.cell(row, 3).value))
    return gaps
