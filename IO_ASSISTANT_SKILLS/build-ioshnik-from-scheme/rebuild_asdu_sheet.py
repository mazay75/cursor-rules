# -*- coding: utf-8 -*-
"""Сборка листа АСДУ из основного листа ИОшника — канон 6 колонок (A:F)."""
from __future__ import annotations

import math
import re
from copy import copy

import openpyxl
from functools import lru_cache
from pathlib import Path

from openpyxl.cell.cell import MergedCell
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.views import Pane, Selection
from openpyxl.worksheet.worksheet import Worksheet

SECTIONS_MAIN = ("СТАТУСЫ", "АВАРИИ", "УСТАВКИ", "КОМАНДЫ")
MAIN_SHEET_SECTION_NAMES = frozenset(
    {"ВХОДЫ", "ВЫХОДЫ", "СТАТУСЫ", "АВАРИИ", "УСТАВКИ", "КОМАНДЫ"}
)
ASDU_SECTIONS = ("СТАТУСЫ", "АВАРИИ", "УСТАВКИ", "КОМАНДЫ")
LAST_COL = 6
MERGE_HI = 6
MAIN_MERGE_HI = 8
SCRUB_COL = 10  # очистить хвост старого 9–10-колоночного АСДУ

# Канон высот шапки АСДУ (эталон ШСАУ-В0.5_В0.5р v2.2) — не копировать с испорченного листа.
ASDU_HEADER_ROW1_HEIGHT = 60.75
ASDU_HEADER_ROW2_HEIGHT = 15.75
ASDU_HEADER_ROW3_HEIGHT = 38.25

ETALON_ASDU_XLSX = Path(
    r"E:/CURSOR/WORK_CURSOR/ОБЪЕКТЫ/Ленинградский вокзал"
    r"/СИСТЕМЫ/вентиляция/современная часть/тип ВВр/ШСАУ-В0.5_В0.5р/ИОшники"
    r"/перечень сигналов ШСАУ-В0.5_В0.5р_v2.2.xlsx"
)

SECTION_FILL = PatternFill(patternType="solid", fgColor="FFD9E1F2")
SECTION_FONT = Font(bold=True)
THIN = Side(style="thin")
MEDIUM = Side(style="medium")
NO_BORDER = Border()
DATA_ALIGN = Alignment(horizontal="center", vertical="center", wrapText=True)
REF_DATA_ROW = 5
TOP_LABEL_FONT = Font(bold=True)
DEFAULT_DATA_ROW_HEIGHT = 15.75
LINE_HEIGHT_PT = 15.75

MW_BIT = re.compile(r"^%MW(\d+)\.(\d+)$", re.I)
ASDU_SECTION_NAMES = frozenset({"СТАТУСЫ", "АВАРИИ", "УСТАВКИ", "КОМАНДЫ", "ПАРАМЕТРЫ"})


def _alignment_with_wrap(algn: Alignment | None, *, horizontal: str = "center") -> Alignment:
    src = algn or DATA_ALIGN
    return Alignment(
        horizontal=src.horizontal or horizontal,
        vertical=src.vertical or "center",
        wrapText=True,
        shrinkToFit=src.shrinkToFit,
        textRotation=src.textRotation,
    )


def _col_chars_per_line(ws: Worksheet, col: int) -> float:
    letter = get_column_letter(col)
    width = ws.column_dimensions[letter].width
    if not width or width <= 0:
        width = 8.43
    return max(1.0, width * 0.95)


def _wrapped_line_count(text: str, chars_per_line: float) -> int:
    if not text:
        return 1
    total = 0
    for part in str(text).split("\n"):
        part = part.strip() or ""
        total = max(total, max(1, math.ceil(len(part) / chars_per_line)))
    return total


def fit_asdu_data_row(ws: Worksheet, row: int) -> None:
    """Перенос текста + высота строки под содержимое A:F."""
    max_lines = 1
    for c in range(1, LAST_COL + 1):
        cell = ws.cell(row, c)
        if isinstance(cell, MergedCell):
            continue
        cell.alignment = _alignment_with_wrap(cell.alignment)
        val = cell.value
        if val is None:
            continue
        max_lines = max(
            max_lines,
            _wrapped_line_count(str(val), _col_chars_per_line(ws, c)),
        )
    ws.row_dimensions[row].height = max(DEFAULT_DATA_ROW_HEIGHT, max_lines * LINE_HEIGHT_PT)


def apply_asdu_data_rows_wrap(ws: Worksheet, first_row: int = 4) -> None:
    for r in range(first_row, ws.max_row + 1):
        if _is_asdu_section_row(ws, r):
            continue
        if isinstance(ws.cell(r, 1).value, (int, float)):
            fit_asdu_data_row(ws, r)


def cabinet_folder_name_to_main_tab(cabinet_folder_name: str) -> str:
    """Имя вкладки Excel: «ШСАУ В6i-В6ир». Папка/файл: «ШСАУ-В6i_В6ир»."""
    name = cabinet_folder_name.strip()
    if name.upper().startswith("ШСАУ-"):
        tail = name[5:]
        if "_" in tail:
            main_part, reserve_part = tail.split("_", 1)
            return f"ШСАУ {main_part}-{reserve_part}"
    return name


def apply_main_sheet_tab_name(main) -> str:
    """Вкладка основного листа = «ШСАУ В6i-В6ир» (из A1 или из «ШСАУ-…_…»)."""
    first = str(main["A1"].value or "").split("\n")[0].strip()
    if not first:
        return main.title
    if first.upper().startswith("ШСАУ-"):
        tab = cabinet_folder_name_to_main_tab(first)
    else:
        tab = first
    tab = tab[:31]
    main.title = tab
    return tab


def find_sections(main: Worksheet) -> dict[str, int]:
    rows: dict[str, int] = {}
    for r in range(1, main.max_row + 1):
        v = main.cell(r, 1).value
        if v in SECTIONS_MAIN:
            rows[v] = r
    return rows


def collect_status_rows(main: Worksheet) -> list[tuple]:
    sec = find_sections(main)
    out = []
    for r in range(sec["СТАТУСЫ"] + 1, sec["АВАРИИ"]):
        b, c = main.cell(r, 2).value, main.cell(r, 3).value
        f, g = main.cell(r, 6).value, main.cell(r, 7).value
        if b or c:
            out.append((b, c, f, g))
    return out


def collect_alarm_rows(main: Worksheet) -> list[tuple]:
    sec = find_sections(main)
    out = []
    for r in range(sec["АВАРИИ"] + 1, sec["УСТАВКИ"]):
        f = main.cell(r, 6).value
        if isinstance(f, str) and f.upper().startswith("%MW"):
            out.append((main.cell(r, 2).value, main.cell(r, 3).value, f, main.cell(r, 7).value))
    return out


def collect_setpoint_rows(main: Worksheet) -> list[tuple]:
    sec = find_sections(main)
    out = []
    for r in range(sec["УСТАВКИ"] + 1, sec["КОМАНДЫ"]):
        b, c = main.cell(r, 2).value, main.cell(r, 3).value
        f, g = main.cell(r, 6).value, main.cell(r, 7).value
        if b or c:
            out.append((b, c, f, g))
    return out


def collect_command_rows(main: Worksheet) -> list[tuple]:
    sec = find_sections(main)
    out = []
    for r in range(sec["КОМАНДЫ"] + 1, main.max_row + 1):
        b, c = main.cell(r, 2).value, main.cell(r, 3).value
        f, g = main.cell(r, 6).value, main.cell(r, 7).value
        if b or c:
            out.append((b, c, f, g))
    return out


def unmerge_area(ws: Worksheet, r_lo: int, r_hi: int, c_lo: int = 1, c_hi: int = SCRUB_COL) -> None:
    for merged in list(ws.merged_cells.ranges):
        if merged.min_row <= r_hi and merged.max_row >= r_lo and merged.min_col <= c_hi and merged.max_col >= c_lo:
            ws.unmerge_cells(str(merged))


def clear_cell_style(cell) -> None:
    if isinstance(cell, MergedCell):
        return
    cell.value = None
    cell.fill = PatternFill()
    cell.font = Font()
    cell.border = NO_BORDER
    cell.alignment = Alignment()


def strip_borders_right_of_table(ws: Worksheet, first_row: int = 3, c_hi: int = 14) -> None:
    """Убрать сетку справа от таблицы A:F — хвост G… от ошибочного apply_medium_borders."""
    for r in range(first_row, ws.max_row + 1):
        for c in range(LAST_COL + 1, c_hi + 1):
            cell = ws.cell(r, c)
            if not isinstance(cell, MergedCell):
                cell.border = NO_BORDER
                cell.fill = PatternFill()


def clear_row(ws: Worksheet, row: int, c_hi: int = SCRUB_COL) -> None:
    for c in range(1, c_hi + 1):
        clear_cell_style(ws.cell(row, c))


def scrub_asdu_legacy_tail(ws: Worksheet) -> None:
    """Убрать хвост старого АСДУ: кол. I–J; G–H с строки 3 без сетки."""
    for merged in list(ws.merged_cells.ranges):
        if merged.min_col > MERGE_HI:
            ws.unmerge_cells(str(merged))
    for r in range(1, ws.max_row + 1):
        for c in range(9, SCRUB_COL + 1):
            clear_cell_style(ws.cell(r, c))
    for r in range(3, ws.max_row + 1):
        for c in range(7, 9):
            clear_cell_style(ws.cell(r, c))
    strip_borders_right_of_table(ws, first_row=3)


def _set_cell_border(cell, top=THIN, bottom=THIN, left=THIN, right=THIN) -> None:
    if isinstance(cell, MergedCell):
        return
    cell.border = Border(top=top, bottom=bottom, left=left, right=right)


def apply_asdu_header_heights(ws: Worksheet) -> None:
    """Фиксированные высоты строк 1–3 — иначе «раздувает» шапку при self style_ref."""
    ws.row_dimensions[1].height = ASDU_HEADER_ROW1_HEIGHT
    ws.row_dimensions[2].height = ASDU_HEADER_ROW2_HEIGHT
    ws.row_dimensions[3].height = ASDU_HEADER_ROW3_HEIGHT


def apply_asdu_freeze_panes(ws: Worksheet, freeze: str = "A4") -> None:
    """Закрепить шапку (1–2) и строку заголовков (3); секция «СТАТУСЫ» с строки 4 прокручивается."""
    ws.freeze_panes = freeze
    sv = ws.sheet_view
    sv.pane = Pane(
        ySplit=3,
        topLeftCell=freeze,
        activePane="bottomLeft",
        state="frozen",
    )
    sv.selection = [Selection(activeCell=freeze, sqref=freeze)]


@lru_cache(maxsize=1)
def load_etalon_asdu_style() -> Worksheet:
    """Эталон оформления АСДУ — 6 кол. A:F, G1/H1 (ШСАУ-В0.5_В0.5р v2.2)."""
    fp = ETALON_ASDU_XLSX
    if not fp.is_file():
        raise FileNotFoundError(f"эталон АСДУ не найден: {fp}")
    wb = openpyxl.load_workbook(fp, read_only=False, data_only=False)
    return wb["АСДУ"]


def resolve_asdu_style_ref(style_ref: Worksheet | None) -> Worksheet:
    """Эталон ШСАУ-В0.5_В0.5р v2.2 — не self-reference испорченного листа."""
    try:
        return load_etalon_asdu_style()
    except FileNotFoundError:
        if style_ref is not None:
            return style_ref
        raise


def apply_asdu_top_block(ws: Worksheet, ref: Worksheet) -> None:
    """Шапка АСДУ строки 1–2: рамка thin; G1/H1 «Тип» и «Адрес Modbus RTU» — жирным."""
    ws["A1"].font = copy(ref["A1"].font) if ref["A1"].font else copy(TOP_LABEL_FONT)
    ws["A1"].alignment = Alignment(horizontal="center", vertical="center", wrapText=True)
    _set_cell_border(ws["A1"])

    src_a2 = ref["A2"]
    ws["A2"].font = copy(src_a2.font) if src_a2.font else Font()
    ws["A2"].alignment = Alignment(horizontal="left", vertical="center", wrapText=True)
    _set_cell_border(ws["A2"])

    for addr in ("G1", "H1", "G2", "H2"):
        dst = ws[addr]
        src = ref[addr]
        if src.font:
            dst.font = copy(src.font)
        elif addr in ("G1", "H1"):
            dst.font = copy(TOP_LABEL_FONT)
        else:
            dst.font = Font()
        dst.alignment = _alignment_with_wrap(src.alignment, horizontal="left" if addr in ("G2", "H2") else "center")
        _set_cell_border(dst)
    apply_asdu_header_heights(ws)


def copy_col_widths(ref: Worksheet, ws: Worksheet) -> None:
    for c in range(1, MERGE_HI + 1):
        letter = get_column_letter(c)
        if ref.column_dimensions[letter].width:
            ws.column_dimensions[letter].width = ref.column_dimensions[letter].width
    for letter in ("G", "H"):
        if ref.column_dimensions[letter].width:
            ws.column_dimensions[letter].width = ref.column_dimensions[letter].width


def _set_border_row(ws: Worksheet, row: int, top, bottom, c_lo: int = 1, c_hi: int = LAST_COL) -> None:
    for c in range(c_lo, c_hi + 1):
        cell = ws.cell(row, c)
        if isinstance(cell, MergedCell):
            continue
        b = cell.border
        left = b.left if b.left and b.left.style else THIN
        right = b.right if b.right and b.right.style else THIN
        cell.border = Border(left=left, right=right, top=top, bottom=bottom)


def write_section_header(ws: Worksheet, row: int, title: str) -> None:
    """Merge A:F + center; medium-рамка — на всех ячейках до merge (иначе Excel режет линию на col A)."""
    unmerge_area(ws, row, row)
    clear_row(ws, row)
    for c in range(1, MERGE_HI + 1):
        cell = ws.cell(row, c)
        cell.fill = copy(SECTION_FILL)
        cell.border = Border(left=THIN, right=THIN, top=MEDIUM, bottom=MEDIUM)
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=MERGE_HI)
    cell = ws.cell(row, 1)
    cell.value = title
    cell.font = copy(SECTION_FONT)
    cell.alignment = Alignment(horizontal="center", vertical="center", wrapText=True)
    cell.fill = copy(SECTION_FILL)
    cell.border = Border(left=THIN, right=THIN, top=MEDIUM, bottom=MEDIUM)
    ws.row_dimensions[row].height = 21.0


def _is_main_section_row(ws: Worksheet, row: int) -> bool:
    a = ws.cell(row, 1).value
    if ws.cell(row, 2).value is not None:
        return False
    if not isinstance(a, str):
        return False
    return a.strip().upper() in MAIN_SHEET_SECTION_NAMES


def _repair_section_header_row(
    ws: Worksheet,
    row: int,
    title: str,
    *,
    merge_hi: int,
    c_lo: int = 1,
) -> None:
    """Железное правило: merge A:merge_hi + horizontal center (не centerContinuous)."""
    unmerge_area(ws, row, row, c_lo=c_lo, c_hi=merge_hi)
    for c in range(c_lo, merge_hi + 1):
        cell = ws.cell(row, c)
        if isinstance(cell, MergedCell):
            continue
        cell.fill = copy(SECTION_FILL)
        cell.border = Border(left=THIN, right=THIN, top=MEDIUM, bottom=MEDIUM)
        cell.value = None
    ws.merge_cells(start_row=row, start_column=c_lo, end_row=row, end_column=merge_hi)
    head = ws.cell(row, c_lo)
    head.value = title
    head.font = copy(SECTION_FONT)
    head.fill = copy(SECTION_FILL)
    head.alignment = Alignment(horizontal="center", vertical="center", wrapText=True)
    head.border = Border(left=THIN, right=THIN, top=MEDIUM, bottom=MEDIUM)
    ws.row_dimensions[row].height = 21.0


def repair_main_section_headers(ws: Worksheet, first_row: int = 4) -> None:
    """Основной лист: заголовки секций — merge A:H + center (после insert_rows/unmerge)."""
    for r in range(first_row, ws.max_row + 1):
        if not _is_main_section_row(ws, r):
            continue
        title = ws.cell(r, 1).value
        if not title:
            continue
        _repair_section_header_row(ws, r, str(title).strip(), merge_hi=MAIN_MERGE_HI)


def repair_asdu_section_borders(ws: Worksheet, first_row: int = 4) -> None:
    """Повтор: merge + center, medium на A:F до merge."""
    for r in range(first_row, ws.max_row + 1):
        if not _is_asdu_section_row(ws, r):
            continue
        title = ws.cell(r, 1).value
        if not title:
            continue
        _repair_section_header_row(ws, r, str(title).strip(), merge_hi=MERGE_HI)


def repair_workbook_section_headers(wb) -> None:
    """Финальный pass: основной лист A:H и АСДУ A:F — всегда merge + center."""
    main = wb[wb.sheetnames[0]]
    repair_main_section_headers(main)
    if "АСДУ" in wb.sheetnames:
        repair_asdu_section_borders(wb["АСДУ"])


def write_data_row(
    ws: Worksheet,
    row: int,
    num: int,
    title,
    var,
    scada,
    rw,
    ref: Worksheet | None = None,
) -> None:
    style_src = ref or ws
    for c in range(1, LAST_COL + 1):
        dst = ws.cell(row, c)
        if isinstance(dst, MergedCell):
            continue
        src = style_src.cell(REF_DATA_ROW, c)
        dst.font = copy(src.font)
        dst.alignment = _alignment_with_wrap(src.alignment)
    ws.cell(row, 1).value = num
    ws.cell(row, 2).value = title
    ws.cell(row, 3).value = var
    ws.cell(row, 4).value = scada
    ws.cell(row, 5).value = rw
    ws.cell(row, 6).value = None
    _set_border_row(ws, row, THIN, THIN)
    fit_asdu_data_row(ws, row)


def _is_asdu_section_row(ws: Worksheet, row: int) -> bool:
    a = ws.cell(row, 1).value
    if ws.cell(row, 2).value is not None:
        return False
    if not isinstance(a, str):
        return False
    return a.strip().upper() in ASDU_SECTION_NAMES


def _set_medium_top_row(ws: Worksheet, row: int, c_lo: int = 1, c_hi: int = LAST_COL) -> None:
    for c in range(c_lo, c_hi + 1):
        cell = ws.cell(row, c)
        if isinstance(cell, MergedCell):
            continue
        b = cell.border
        left = b.left if b.left and b.left.style else THIN
        right = b.right if b.right and b.right.style else THIN
        bottom = b.bottom if b.bottom and b.bottom.style else THIN
        cell.border = Border(left=left, right=right, top=MEDIUM, bottom=bottom)


def apply_asdu_medium_borders(ws: Worksheet, last_col: int = LAST_COL, scada_col: int = 4) -> list[str]:
    """Medium-границы АСДУ — общий канон apply_medium_borders (модули + MW-слова)."""
    from apply_medium_borders import apply_medium_borders

    return apply_medium_borders(ws, last_col=last_col, scada_col=scada_col)


def apply_asdu_table_borders(ws: Worksheet, header_row: int = 3, last_row: int | None = None) -> None:
    if last_row is None:
        last_row = ws.max_row
    _set_border_row(ws, header_row, THIN, THIN)


def rebuild_asdu_from_main(
    main: Worksheet,
    asdu: Worksheet,
    *,
    style_ref: Worksheet | None = None,
    object_name: str = "Ленинградский вокзал",
) -> dict[str, int]:
    ref = resolve_asdu_style_ref(style_ref or asdu)
    copy_col_widths(ref, asdu)

    scrub_asdu_legacy_tail(asdu)

    a1_first = str(main["A1"].value or "").split("\n")[0].strip()
    rtu = int(main["J2"].value or 0)
    type_raw = str(main["I2"].value or "").strip()
    if type_raw.lower().startswith("тип "):
        type_raw = type_raw[4:].strip()
    # G1 «Тип:» — подпись; G2 только код типа (ВВр, В, …), без слова «тип».
    unmerge_area(asdu, 1, 4)
    asdu.merge_cells("A1:F1")
    asdu.merge_cells("A2:F2")

    asdu["A1"].value = f"{a1_first}\nАСДУ\n{object_name}"
    asdu["A2"].value = main["A2"].value
    asdu["G1"].value = "Тип:"
    asdu["H1"].value = "Адрес Modbus RTU:"
    asdu["G2"].value = type_raw
    asdu["H2"].value = rtu

    ref_a1 = ref["A1"]
    asdu["A1"].font = copy(ref_a1.font) if ref_a1.font else copy(TOP_LABEL_FONT)
    asdu["A1"].alignment = Alignment(horizontal="center", vertical="center", wrapText=True)
    asdu["A2"].alignment = Alignment(horizontal="left", vertical="center", wrapText=True)
    apply_asdu_top_block(asdu, ref)
    apply_asdu_header_heights(asdu)

    headers = (
        (1, "№ п/п"),
        (2, "Наименование"),
        (3, "Имя"),
        (4, "Адрес\nв СКАДе"),
        (5, "Чтение/\nЗапись"),
        (6, "Примечание"),
    )
    for col, text in headers:
        asdu.cell(3, col).value = text
        dst = asdu.cell(3, col)
        src = ref.cell(3, col)
        dst.font = copy(src.font)
        dst.fill = copy(src.fill)
        dst.alignment = _alignment_with_wrap(src.alignment)
        dst.border = copy(src.border)
    asdu.row_dimensions[3].height = ASDU_HEADER_ROW3_HEIGHT

    blocks = {
        "СТАТУСЫ": collect_status_rows(main),
        "АВАРИИ": collect_alarm_rows(main),
        "УСТАВКИ": collect_setpoint_rows(main),
        "КОМАНДЫ": collect_command_rows(main),
    }

    unmerge_area(asdu, 4, asdu.max_row)
    for r in range(4, asdu.max_row + 1):
        clear_row(asdu, r)

    row = 4
    num = 1
    section_at: dict[str, int] = {}
    for title in ASDU_SECTIONS:
        section_at[title] = row
        write_section_header(asdu, row, title)
        row += 1
        for title_ru, var, scada, rw in blocks[title]:
            write_data_row(asdu, row, num, title_ru, var, scada, rw, ref=ref)
            num += 1
            row += 1

    apply_asdu_medium_borders(asdu)
    apply_asdu_data_rows_wrap(asdu, first_row=4)
    repair_asdu_section_borders(asdu, first_row=4)
    scrub_asdu_legacy_tail(asdu)
    strip_borders_right_of_table(asdu, first_row=3)
    asdu["G1"].value = "Тип:"
    asdu["H1"].value = "Адрес Modbus RTU:"
    asdu["G2"].value = type_raw
    asdu["H2"].value = rtu
    apply_asdu_top_block(asdu, ref)
    apply_asdu_freeze_panes(asdu)
    return {"last_row": row - 1, "data_rows": num - 1, **section_at}
