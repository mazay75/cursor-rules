# -*- coding: utf-8 -*-
"""Пакет: перенос текста + высота строки примечания xAlarmStop (последняя версия → bump)."""
from __future__ import annotations

import json
import shutil
import sys
import uuid
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))

from ioshnik_version import latest_version_path, next_version_path
from xalarm_stop_remark import apply_xalarm_stop_remark

BASE = Path(r"E:/CURSOR/WORK_CURSOR/ОБЪЕКТЫ/Ленинградский вокзал/СИСТЕМЫ/вентиляция")
TMP = Path(r"E:/CURSOR/tmp")


def process_file(src: Path, system: str) -> dict:
    ios = src.parent
    out = next_version_path(ios, system)
    wb = openpyxl.load_workbook(src)
    main = wb[wb.sheetnames[0]]
    info = apply_xalarm_stop_remark(main)
    if info["di_row"] is None:
        wb.close()
        return {
            "system": system,
            "from": src.name,
            "skipped": True,
            "reason": "нет xAlarmStop на DI",
        }
    atomic = TMP / f"_wb_atomic_{uuid.uuid4().hex}.xlsx"
    wb.save(atomic)
    wb.close()
    shutil.move(str(atomic), str(out))
    return {
        "system": system,
        "from": src.name,
        "to": out.name,
        "skipped": False,
        "di_row": info["di_row"],
        "row_height": info["row_height"],
    }


def main() -> None:
    report: list[dict] = []
    for ios_dir in sorted(BASE.rglob("ИОшники")):
        system = ios_dir.parent.name.strip()
        try:
            src = latest_version_path(ios_dir, system)
        except FileNotFoundError:
            continue
        if not list(ios_dir.glob("перечень сигналов*.xlsx")):
            continue
        print("...", system, src.name)
        report.append(process_file(src, system))
    bumped = sum(1 for r in report if not r.get("skipped"))
    skipped = sum(1 for r in report if r.get("skipped"))
    out_json = TMP / "batch_xalarm_stop_remark_report.json"
    out_json.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Done: bumped {bumped}, skipped {skipped}, total {len(report)}")


if __name__ == "__main__":
    main()
