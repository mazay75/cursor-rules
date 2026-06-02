# -*- coding: utf-8 -*-
"""Финализация ИОшника ВВр: вкладка «ШСАУ …-…», A1, лист АСДУ по эталону v2.1."""
from __future__ import annotations

import re
import uuid
from copy import copy
from pathlib import Path

import openpyxl

from apply_medium_borders import apply_medium_borders, scan_border_issues
from ensure_mw_bit_grid import ensure_mw_bit_grid_simple
from patch_vvr_dual_fan_mw import apply_dual_fan_mw
from rebuild_asdu_sheet import (
    apply_main_sheet_tab_name,
    cabinet_folder_name_to_main_tab,
    rebuild_asdu_from_main,
    repair_workbook_section_headers,
)
from renumber_column_a import renumber_column_a
from validate_exhaust_canon import validate_exhaust_canon_workbook
from apply_main_data_styles import apply_asdu_data_row_styles, apply_main_data_row_styles
from xalarm_stop_remark import apply_xalarm_stop_remark
from validate_vvr_ioshnik import validate_vvr_workbook
from ioshnik_version import latest_version_path, next_version_path

ETALON_ASDU = Path(
    r"E:/CURSOR/WORK_CURSOR/ОБЪЕКТЫ/Ленинградский вокзал"
    r"/СИСТЕМЫ/вентиляция/современная часть/тип ВВр/ШСАУ-В0.5_В0.5р/ИОшники"
    r"/перечень сигналов ШСАУ-В0.5_В0.5р_v2.2.xlsx"
)
TMP = Path(r"E:/CURSOR/tmp")

VVr_SYSTEM_TYPE = "ВВр"


def apply_vvr_system_type(main) -> None:
    """Основной лист: тип резервированной вытяжки — всегда «ВВр»."""
    main["I1"].value = "Тип:"
    main["J1"].value = "Адрес Modbus RTU:"
    main["I2"].value = VVr_SYSTEM_TYPE


def apply_main_a1_first_line(main, system_folder_name: str) -> None:
    tab = cabinet_folder_name_to_main_tab(system_folder_name.strip())
    raw = main["A1"].value
    lines = str(raw or "").split("\n")
    if not lines:
        main["A1"].value = f"{tab}\nЛенинградский вокзал"
        return
    lines[0] = tab
    if len(lines) < 2 or not lines[1].strip():
        lines = [tab, "Ленинградский вокзал"]
    main["A1"].value = "\n".join(lines)


def finalize_workbook(wb, system_folder_name: str, style_ref_path: Path | None = None) -> None:
    ref_path = style_ref_path or ETALON_ASDU
    ref_wb = openpyxl.load_workbook(ref_path)
    main = wb[wb.sheetnames[0]]
    if "АСДУ" not in wb.sheetnames:
        raise ValueError("нет листа АСДУ")
    asdu = wb["АСДУ"]
    apply_main_a1_first_line(main, system_folder_name)
    apply_vvr_system_type(main)
    apply_main_sheet_tab_name(main)
    apply_dual_fan_mw(main)
    ensure_mw_bit_grid_simple(main)
    from leningrad_exhaust_canon import apply_exhaust_canon

    apply_exhaust_canon(main)
    apply_medium_borders(main, last_col=8)
    repair_workbook_section_headers(wb)
    renumber_column_a(main)
    apply_main_data_row_styles(main)
    apply_xalarm_stop_remark(main)
    rebuild_asdu_from_main(main, asdu, style_ref=ref_wb["АСДУ"])
    apply_asdu_data_row_styles(asdu)
    issues = validate_exhaust_canon_workbook(wb)
    if not issues:
        issues = validate_vvr_workbook(wb)
    if issues:
        ref_wb.close()
        raise ValueError("validate_vvr_ioshnik:\n" + "\n".join(issues[:20]))
    ref_wb.close()


def finalize_file(src: Path, system_folder_name: str, out: Path | None = None) -> Path:
    out = out or next_version_path(src.parent, system_folder_name)
    if out.exists():
        raise FileExistsError(out)
    atom = TMP / f"_wb_atomic_{uuid.uuid4().hex}.xlsx"
    import shutil

    shutil.copy2(src, atom)
    wb = openpyxl.load_workbook(atom)
    finalize_workbook(wb, system_folder_name)
    wb.save(atom)
    wb.close()
    shutil.move(str(atom), str(out))
    return out
