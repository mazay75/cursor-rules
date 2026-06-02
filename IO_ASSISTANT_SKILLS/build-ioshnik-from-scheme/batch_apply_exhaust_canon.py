# -*- coding: utf-8
"""Пакетное применение канона v1.1 — все ИОшники вытяжек Ленинградский."""
from __future__ import annotations

import json
import shutil
import sys
import uuid
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))

from apply_medium_borders import apply_medium_borders, scan_border_issues
from ensure_mw_bit_grid import ensure_mw_bit_grid_simple
from finalize_vvr_ioshnik import latest_version_path, next_version_path
from leningrad_exhaust_canon import apply_exhaust_canon
from rebuild_asdu_sheet import (
    load_etalon_asdu_style,
    rebuild_asdu_from_main,
    repair_workbook_section_headers,
)
from renumber_column_a import renumber_column_a
from validate_exhaust_canon import validate_exhaust_canon_workbook
from xalarm_stop_remark import apply_xalarm_stop_remark
from apply_main_data_styles import apply_asdu_data_row_styles, apply_main_data_row_styles

BASE = Path(r"E:/CURSOR/WORK_CURSOR/ОБЪЕКТЫ/Ленинградский вокзал/СИСТЕМЫ/вентиляция")
TMP = Path(r"E:/CURSOR/tmp")


def vent_type_of(cab: Path) -> str:
    for p in cab.parts:
        if p.startswith("тип "):
            return p.replace("тип ", "")
    return "?"


def process_file(src: Path, system: str, vtype: str) -> dict:
    ios = src.parent
    out = next_version_path(ios, system)
    wb = openpyxl.load_workbook(src)
    main = wb[wb.sheetnames[0]]
    ensure_mw_bit_grid_simple(main)
    stats = apply_exhaust_canon(main, folder_type=vtype)
    apply_medium_borders(main, last_col=8)
    repair_workbook_section_headers(wb)
    renumber_column_a(main)
    apply_main_data_row_styles(main)
    apply_xalarm_stop_remark(main)
    if "АСДУ" in wb.sheetnames:
        rebuild_asdu_from_main(main, wb["АСДУ"], style_ref=load_etalon_asdu_style())
        apply_asdu_data_row_styles(wb["АСДУ"])
        apply_medium_borders(wb["АСДУ"], last_col=6, scada_col=4)
    border_issues = scan_border_issues(main, last_col=8)
    if "АСДУ" in wb.sheetnames:
        border_issues.extend(
            scan_border_issues(wb["АСДУ"], last_col=6, scada_col=4)
        )
    issues = validate_exhaust_canon_workbook(wb)
    if border_issues:
        issues = issues + [f"border: {x}" for x in border_issues[:10]]
    if issues:
        wb.close()
        return {"system": system, "type": vtype, "from": src.name, "to": out.name, "ok": False, "issues": issues[:20], "stats": stats}
    atomic = TMP / f"_wb_atomic_{uuid.uuid4().hex}.xlsx"
    wb.save(atomic)
    wb.close()
    shutil.move(str(atomic), str(out))
    return {"system": system, "type": vtype, "from": src.name, "to": out.name, "ok": True, "issues": [], "stats": stats}


def main():
    report = []
    for ios_dir in sorted(BASE.rglob("ИОшники")):
        cab = ios_dir.parent
        system = cab.name.strip()
        vtype = vent_type_of(cab)
        try:
            src = latest_version_path(ios_dir, system)
        except FileNotFoundError:
            continue
        if not list(ios_dir.glob("перечень сигналов*.xlsx")):
            continue
        print("...", system, src.name)
        report.append(process_file(src, system, vtype))
    ok = sum(1 for r in report if r["ok"])
    out_json = TMP / "batch_exhaust_canon_report.json"
    out_json.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Done: {ok}/{len(report)}")


if __name__ == "__main__":
    main()
