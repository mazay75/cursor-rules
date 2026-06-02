# -*- coding: utf-8 -*-
"""Тип Вг: сборка перечней из PDF (3mod, два вентилятора) + финализация по канону v1.5."""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import uuid
from pathlib import Path

import fitz
import openpyxl
from openpyxl.cell.cell import MergedCell
from openpyxl.styles import PatternFill
from openpyxl.worksheet.views import Pane, Selection

from apply_medium_borders import apply_medium_borders, scan_border_issues
from finalize_vg_ioshnik import finalize_workbook
from ioshnik_version import next_version_path
from renumber_column_a import renumber_column_a, scan_column_a_gaps
from scheme_pdf_pick import find_scheme_dir, pick_scheme_pdf

BASE = Path(
    r"E:/CURSOR/WORK_CURSOR/ОБЪЕКТЫ/Ленинградский вокзал/СИСТЕМЫ/вентиляция"
)
VG_ROOT = BASE / "современная часть/тип Вг (несколько вытяжек в одном шкафу)"
SRC = (
    BASE
    / "историческая часть/тип В"
    / "ШСАУ-В1и/ИОшники/перечень сигналов ШСАУ-В1и_v5.8.xlsx"
)
TEMPLATE_OLD = "ШСАУ-В1и"
TMP = Path(r"E:/CURSOR/tmp")
RTU_START = 81

FILL_NONE = PatternFill(fill_type=None)
YELLOW_RGB_SUFFIX = ("FFEB9C", "FFFF00", "FFFFFF00")

DAMP_VARS = frozenset(
    {
        "xStatusQFDamps",
        "xStatusPowerDamps",
        "xStatusDamp1",
        "xStatusDamp2",
        "xAlarmDamp1",
        "xAlarmDamp2",
        "xAlarmDamp_Fan1",
        "xAlarmQF_Damp1",
        "SP_DelAlarmDamp",
        "SP_DelAlrmDampOn",
        "SP_DelAlrmDampOff",
        "xDamp1",
        "xDamp2",
    }
)
FC_VARS = frozenset({"xAlarmFC", "SP_SpeedFC"})

LABEL_MAP = {
    "Режим АВТОМАТ": ('Переключатель "режим Авто"', "xAutoMode"),
    "ДИСТ. реж. запуска": ('Переключатель "режим ДУ"', "xRemote"),
    "ДИСТ реж. запуска": ('Переключатель "режим ДУ"', "xRemote"),
    "ДИСТ  реж  запуска": ('Переключатель "режим ДУ"', "xRemote"),
    "ПОЖАР": ("Пожар", "xFire"),
    "ВВОД  питания": ("Ввод питания", "xStatusU"),
    "ВВОД питания": ("Ввод питания", "xStatusU"),
    "Вскрытие  шкафа": ("Вскрытие шкафа", "xStatusDoor"),
    "Вскрытие шкафа": ("Вскрытие шкафа", "xStatusDoor"),
    "ВНЕШНИЕ  цепи": ("Питание внешних цепей в норме", "xStatusUext"),
    "ВНЕШНИЕ цепи": ("Питание внешних цепей в норме", "xStatusUext"),
    "Питание цепей управл.": ("Питание цепей управления в норме", "xStatusUcontrl"),
    "ВКЛЮЧЕН вентилятор 1": ("Отклик от контактора, вентилятор 1", "xStatusKM1"),
    "ВКЛЮЧЕН вентилятор": ("Отклик от контактора, вентилятор 1", "xStatusKM1"),
    "Термозащита вент. 1": ("Термозащита вентилятора 1", "xStatusTK1"),
    "Термозащита вент.": ("Термозащита вентилятора", "xStatusTK1"),
    "Защита вентилятора 1": ("Автомат защиты вентилятора 1", "xStatusQFFan1"),
    "Защита вентилятора": ("Автомат защиты вентилятора 1", "xStatusQFFan1"),
    "РАБОТА вентилятора 1": (
        "Датчик перепада давления (прессостат) вентилятора 1",
        "xStatusDPD1",
    ),
    "РАБОТА вентилятора": (
        "Датчик перепада давления (прессостат) вентилятора",
        "xStatusDPD1",
    ),
    "Выбор вентилятора": ("Выбор вентилятора (ОСН/РЕЗ)", "xSWFanChoice"),
    "ВКЛЮЧЕН вентилятор 2": ("Отклик от контактора, вентилятор 2", "xStatusKM2"),
    "Термозащита вент. 2": ("Термозащита вентилятора 2", "xStatusTK2"),
    "Защита вентилятора 2": ("Автомат защиты вентилятора 2", "xStatusQFFan2"),
    "РАБОТА вентилятора 2": (
        "Датчик перепада давления (прессостат) вентилятора 2",
        "xStatusDPD2",
    ),
    "Питание прив. заслонок": ("Питание приводов заслонок", "xStatusQFDamps"),
    "Заслонка 1 открыта": ("Заслонка 1 открыта", "xStatusDamp1"),
    "Заслонка открыта": ("Заслонка открыта", "xStatusDamp1"),
    "Заслонка 2 открыта": ("Заслонка 2 открыта", "xStatusDamp2"),
    "Сблокировка": ("Сблокировка", "xBlockStatus"),
    "Внешний  ПУСК": ("Внешний пуск", "xStartStop"),
    "Внешний ПУСК": ("Внешний пуск", "xStartStop"),
    "ПУСК\\СТОП ПДУ": ("Пуск / Стоп ПДУ", "xPDU_Start_Stop"),
    "ПУСК\\СТОП ПДУ 1": ("Пуск / Стоп ПДУ 1", "xPDU_Start_Stop"),
    "ПУСК\\СТОП ПДУ 2": ("Пуск / Стоп ПДУ 2", "xStartStop_PDU_2"),
    "АВАРИЯ ПЧ": ("Авария преобразователя частоты", "xAlarmFC"),
    "Резерв +24В": ("Резерв", None),
    "": ("Резерв", None),
}

OUT_LABEL_MAP = {
    "Неисправность общая": ("Общая неисправность", "xAlarmGlobal"),
    "Общая неисправность": ("Общая неисправность", "xAlarmGlobal"),
    "ПУСК вентилятора 1": ("Пуск вентилятора 1", "xFan1"),
    "ПУСК вентилятора": ("Пуск вентилятора", "xFan1"),
    "ПУСК вентилятора 2": ("Пуск вентилятора 2", "xFan2"),
    "Готвоность к ДУ": ("Готовность к ДУ", "xRemoteStdby"),
    "Готовность к ДУ": ("Готовность к ДУ", "xRemoteStdby"),
    "Неисправность вент. 1": ("Неисправность вентилятора 1", "xAlarmFan1"),
    "Неисправность вент.": ("Неисправность вентилятора", "xAlarmFan1"),
    "Неисправность вент. 2": ("Неисправность вентилятора 2", "xAlarmFan2"),
    "Открыть заслонку 1": ("Открыть заслонку 1", "xDamp1"),
    "Открыть заслонку": ("Открыть заслонку", "xDamp1"),
    "Открыть заслонку 2": ("Открыть заслонку 2", "xDamp2"),
    "Резерв +24В": ("Резерв", "xReserveDO"),
    "": ("Резерв", None),
}


def norm_label(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip())


def lookup_label(label_map: dict, label: str) -> tuple[str, str | None]:
    key = norm_label(label)
    for k, v in label_map.items():
        if norm_label(k) == key:
            return v
    return label_map[""]


def parse_klemnik(text: str) -> dict[tuple[str, str], str]:
    lines = [ln.strip() for ln in text.splitlines()]
    res: dict[tuple[str, str], str] = {}
    for idx, line in enumerate(lines):
        if not re.match(r"^-A[234]$", line):
            continue
        mod = "A" + line[2:]
        ch = lines[idx + 1] if idx + 1 < len(lines) else ""
        label = norm_label(lines[idx - 1] if idx >= 1 else "")
        if not re.match(r"^CH\d+$", ch):
            continue
        if label in {"A1", "A2", "---"} or label.startswith("-") or re.match(r"^CH", label):
            label = ""
        if re.match(r"^\d+$", label):
            label = ""
        res.setdefault((mod, ch), label)
    return res


def detect_layout(text: str) -> str:
    if re.search(r"-A4\nLB241DO16", text) or re.search(r"-A4\nCH0", text):
        return "3mod"
    return "2mod"


def detect_has_fc(km: dict, text: str) -> bool:
    if any("ПЧ" in norm_label(v) for v in km.values()):
        return True
    return "АВАРИЯ ПЧ" in text or "АВАРИЯ  ПЧ" in text


def detect_has_damper(km: dict) -> bool:
    return any("аслон" in norm_label(v).lower() for v in km.values())


def vg_sort_key(name: str) -> tuple:
    m = re.search(r"ШСАУ-?\s*В([\d.]+)", name)
    if not m:
        return (1, name)
    key: list = []
    for part in re.split(r"[._]", m.group(1)):
        key.append((0, int(part)) if part.isdigit() else (1, part))
    return (0, tuple(key))


def asdu_subtitle(system: str) -> str:
    return f"{system}\nВытяжка, современная часть, тип Вг"


def pdf_map(system: str) -> tuple[dict, str, str, bool, bool]:
    cabinet = VG_ROOT / system
    scheme_dir = find_scheme_dir(cabinet)
    if scheme_dir is None:
        raise FileNotFoundError(f"Нет папки схем в {cabinet}")
    pdf = pick_scheme_pdf(scheme_dir).path
    doc = fitz.open(pdf)
    text = "".join(doc.load_page(i).get_text() for i in range(len(doc)))
    doc.close()
    km = parse_klemnik(text)
    layout = detect_layout(text)
    if layout != "3mod":
        raise RuntimeError(f"{system}: ожидался 3mod, получен {layout}")
    return km, pdf.name, layout, detect_has_fc(km, text), detect_has_damper(km)


def reserve_name(idx: int) -> str:
    return f"Резерв {idx}" if idx > 0 else "Резерв"


def apply_io_row(ws, row: int, mod: str, pin: str, label: str, reserve_idx: int) -> None:
    title, var = lookup_label(LABEL_MAP, label)
    if var is None and label in ("", "Резерв +24В", "---"):
        title = reserve_name(reserve_idx)
        var = None
    ws.cell(row, 2).value = title
    ws.cell(row, 3).value = var
    ws.cell(row, 4).value = mod
    ws.cell(row, 5).value = pin
    ws.cell(row, 6).value = None
    ws.cell(row, 7).value = None
    if not isinstance(ws.cell(row, 8), MergedCell):
        ws.cell(row, 8).value = None


def apply_do_row(ws, row: int, mod: str, pin: str, label: str, reserve_idx: int) -> None:
    title, var = lookup_label(OUT_LABEL_MAP, label)
    if var is None and label in ("", "Резерв +24В", "---"):
        title = reserve_name(reserve_idx)
    ws.cell(row, 2).value = title
    ws.cell(row, 3).value = var
    ws.cell(row, 4).value = mod
    ws.cell(row, 5).value = pin
    ws.cell(row, 6).value = None
    ws.cell(row, 7).value = None
    if not isinstance(ws.cell(row, 8), MergedCell):
        ws.cell(row, 8).value = None


def strip_vars(ws, vars_to_strip: frozenset[str]) -> int:
    n = 0
    for r in range(1, ws.max_row + 1):
        var = ws.cell(r, 3).value
        if var in vars_to_strip:
            ws.cell(r, 2).value = None
            ws.cell(r, 3).value = None
            if not isinstance(ws.cell(r, 8), MergedCell):
                ws.cell(r, 8).value = None
            n += 1
    return n


def strip_equipment(wb, has_fc: bool, has_damper: bool) -> dict:
    strip: set[str] = set()
    if not has_damper:
        strip |= DAMP_VARS
    if not has_fc:
        strip |= FC_VARS
    if not strip:
        return {"stripped": 0, "vars": []}
    total = 0
    for ws in wb.worksheets:
        total += strip_vars(ws, frozenset(strip))
    return {"stripped": total, "vars": sorted(strip)}


def set_modbus_rtu(wb, rtu: int) -> None:
    for ws in wb.worksheets:
        if ws["J1"].value and "Modbus" in str(ws["J1"].value):
            ws["I1"].value = "Тип:"
            ws["J1"].value = "Адрес Modbus RTU:"
            ws["I2"].value = "Вг"
            ws["J2"].value = rtu
            ws.cell(2, 10).value = rtu


def place_x_alarm_stop_a3(ws, km: dict) -> tuple[str, int] | None:
    placed = False
    for i in range(16):
        label = km.get(("A3", f"CH{i}"), "")
        row = 21 + i
        if not placed and label in ("Резерв +24В", "---", ""):
            ws.cell(row, 2).value = "Аварийный стоп"
            ws.cell(row, 3).value = "xAlarm_Stop"
            ws.cell(row, 4).value = "A3"
            ws.cell(row, 5).value = f"DI{i}"
            placed = True
            return f"A3 DI{i} ({label or 'резерв'})", row
    return None


def is_bright_yellow(cell) -> bool:
    f = cell.fill
    if f.patternType != "solid":
        return False
    rgb = getattr(f.fgColor, "rgb", None)
    return bool(rgb and str(rgb).upper().endswith(YELLOW_RGB_SUFFIX))


def clear_spurious_yellow_inputs(ws, ranges: list[tuple[int, int]]) -> int:
    n = 0
    for first_row, last_row in ranges:
        for r in range(first_row, last_row + 1):
            for col in range(1, 9):
                cell = ws.cell(r, col)
                if isinstance(cell, MergedCell):
                    continue
                if is_bright_yellow(cell):
                    cell.fill = FILL_NONE
                    n += 1
    return n


def clear_remarks(ws, header_row: int, col: int = 8) -> None:
    for r in range(1, ws.max_row + 1):
        if r == header_row:
            continue
        cell = ws.cell(r, col)
        if not isinstance(cell, MergedCell):
            cell.value = None


def replace_in_cell(val, old: str, new: str):
    if val is None:
        return None
    if isinstance(val, str):
        return val.replace(old, new)
    return val


def rename_legacy_vars(wb) -> None:
    repl = {
        "xStatusRemote": "xRemote",
        "xStatusUcontr": "xStatusUcontrl",
        "xStatusPower": "xStatusU",
        "xStatusKM_Fan1": "xStatusKM1",
        "xStatusTK_Fan1": "xStatusTK1",
        "xStatusQF_Fan1": "xStatusQFFan1",
        "xStatusDPD_Fan1": "xStatusDPD1",
        "xStatusPowerDamps": "xStatusQFDamps",
        "xStatusBlock": "xBlockStatus",
        "xStartStop_PDU": "xPDU_Start_Stop",
        "xAlarmStop": "xAlarm_Stop",
        "wEH0": "wEH01",
        "wEH1": "wEH11",
        "wEM0": "wEM01",
    }
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for cell in row:
                if isinstance(cell, MergedCell):
                    continue
                if cell.value in repl:
                    cell.value = repl[cell.value]


def fix_sheet_view(ws, freeze: str = "A4") -> None:
    ws.freeze_panes = freeze
    y = int(freeze[1:]) - 1
    ws.sheet_view.pane = Pane(ySplit=y, topLeftCell=freeze, activePane="bottomLeft", state="frozen")
    ws.sheet_view.selection = [Selection(activeCell=freeze, sqref=freeze)]


def all_cabinets() -> list[str]:
    if not VG_ROOT.is_dir():
        return []
    return sorted(
        (d.name for d in VG_ROOT.iterdir() if d.is_dir()),
        key=vg_sort_key,
    )


def cabinet_has_ioshnik(system: str) -> bool:
    ios = VG_ROOT / system / "ИОшники"
    if not ios.exists():
        return False
    return any(f.suffix == ".xlsx" and not f.name.startswith("~") for f in ios.iterdir())


def first_or_next_path(ioshnik_dir: Path, system: str) -> Path:
    pat = f"перечень сигналов {system}_v*.xlsx"
    files = [f for f in ioshnik_dir.glob(pat) if not f.name.startswith("~")]
    if not files:
        return ioshnik_dir / f"перечень сигналов {system}_v1.0.xlsx"
    return next_version_path(ioshnik_dir, system)


def build(system: str, rtu: int) -> dict:
    km, pdf_name, layout, has_fc, has_damper = pdf_map(system)

    out_dir = VG_ROOT / system / "ИОшники"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = first_or_next_path(out_dir, system)
    if out_path.exists():
        raise FileExistsError(f"Файл уже существует: {out_path.name}")

    atom = TMP / f"_wb_atomic_{uuid.uuid4().hex}.xlsx"
    shutil.copy2(SRC, atom)
    wb = openpyxl.load_workbook(atom)

    if TEMPLATE_OLD in wb.sheetnames:
        wb[TEMPLATE_OLD].title = system
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for cell in row:
                if isinstance(cell, MergedCell):
                    continue
                cell.value = replace_in_cell(cell.value, TEMPLATE_OLD, system)

    main = wb[system]
    asdu = wb["АСДУ"]
    main["A1"].value = f"{system}\nЛенинградский вокзал"
    asdu["A1"].value = asdu_subtitle(system)

    a2_res = 0
    for i in range(16):
        ch = f"CH{i}"
        label = km.get(("A2", ch), "")
        if label in ("", "Резерв +24В", "---"):
            a2_res += 1
        else:
            a2_res = 0
        apply_io_row(main, 5 + i, "A2", f"DI{i}", label, a2_res if label in ("", "Резерв +24В", "---") else 0)

    a3_res = 0
    for i in range(16):
        ch = f"CH{i}"
        label = km.get(("A3", ch), "")
        if label in ("", "Резерв +24В", "---"):
            a3_res += 1
        else:
            a3_res = 0
        apply_io_row(main, 21 + i, "A3", f"DI{i}", label, a3_res if label in ("", "Резерв +24В", "---") else 0)

    stop_info = place_x_alarm_stop_a3(main, km)
    stop_row = stop_info[1] if stop_info else None

    do_res = 0
    for i in range(16):
        ch = f"CH{i}"
        label = km.get(("A4", ch), "")
        if label in ("", "Резерв +24В", "---"):
            do_res += 1
        else:
            do_res = 0
        apply_do_row(main, 38 + i, "A4", f"DO{i}", label, do_res if label in ("", "Резерв +24В", "---") else 0)

    rename_legacy_vars(wb)
    strip_info = strip_equipment(wb, has_fc, has_damper)

    clear_remarks(main, 3)
    clear_remarks(asdu, 4)
    set_modbus_rtu(wb, rtu)

    clear_spurious_yellow_inputs(main, [(5, 20), (21, 36)])

    finalize_workbook(wb, system)

    gaps = scan_column_a_gaps(main)
    if gaps:
        raise RuntimeError(f"{system}: пропуски № п/п: {gaps[:5]}")

    fix_sheet_view(main, "A4")
    fix_sheet_view(asdu, "A5")

    issues_main = scan_border_issues(main, 8)
    if issues_main:
        raise RuntimeError(f"{system}: borders {issues_main}")

    wb.save(atom)
    wb.close()
    shutil.move(str(atom), str(out_path))

    return {
        "system": system,
        "version": out_path.name.split("_")[-1].replace(".xlsx", ""),
        "layout": layout,
        "pdf": pdf_name,
        "rtu": rtu,
        "has_fc": has_fc,
        "has_damper": has_damper,
        "xAlarmStop_row": stop_row,
        "stripped": strip_info,
        "path": str(out_path),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Тип Вг: перечни из PDF.")
    parser.add_argument(
        "--systems",
        nargs="*",
        help="Явный список шкафов (имена папок под типом Вг)",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Пересобрать перечни для всех шкафов (новая _vX.Y после max на диске), а не только где нет .xlsx",
    )
    args = parser.parse_args()

    cabinets = all_cabinets()
    rtu_map = {name: RTU_START + i for i, name in enumerate(cabinets)}
    if args.systems:
        to_build = args.systems
    elif args.all:
        to_build = cabinets
    else:
        to_build = [s for s in cabinets if not cabinet_has_ioshnik(s)]

    built: list[dict] = []
    errors: list[dict] = []

    print(f"RTU map: {rtu_map}")
    print(f"Build {len(to_build)} cabinet(s)")

    for system in to_build:
        try:
            info = build(system, rtu_map[system])
            built.append(info)
            print(
                "OK",
                system,
                info["version"],
                "RTU",
                info["rtu"],
                "damp",
                info["has_damper"],
                "->",
                Path(info["path"]).name,
            )
        except Exception as exc:
            errors.append({"system": system, "error": str(exc)})
            print("FAIL", system, exc)

    rep = {"built": built, "errors": errors, "rtu_map": rtu_map}
    out = TMP / "vg_ioshnik_batch_report.json"
    out.write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print("report", out)
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
