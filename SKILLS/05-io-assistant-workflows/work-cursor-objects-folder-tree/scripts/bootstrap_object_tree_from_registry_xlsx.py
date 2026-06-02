# -*- coding: utf-8 -*-
"""Дерево папок объекта: корень = каталог, где лежит реестр .xlsx."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import openpyxl

# --- настройка под объект -------------------------------------------------
# Корень объекта = родитель REGISTRY_XLSX (рядом с реестром типов).
REGISTRY_XLSX = Path(
    r"E:/CURSOR/WORK_CURSOR/ОБЪЕКТЫ/Ленинградский вокзал/ЛенВокзал_по_типам_13_12_2025.xlsx"
)
# Отчёт (JSON); None — не писать файл, только stdout
REPORT_JSON: Path | None = Path(r"E:/CURSOR/tmp/lenvokzal_mkdirs_report.json")

STANDARD_SUBDIRS = (
    "программы",
    "панельки",
    "ямлы",
    "ИОшники",
    "схемы, чертежи",
)
# ---------------------------------------------------------------------------


def sanitize(s: str) -> str:
    s = str(s).strip()
    s = re.sub(r'[<>:"/\\|?*]', "_", s)
    s = re.sub(r"[\x00-\x1f]", "", s)
    s = s.rstrip(". ")
    return s if s else "_Без_имени"


def ensure_system_subdirs(system_dir: Path) -> None:
    for name in STANDARD_SUBDIRS:
        (system_dir / name).mkdir(parents=True, exist_ok=True)


def run(xlsx: Path, report_json: Path | None) -> dict:
    base = xlsx.parent
    wb = openpyxl.load_workbook(xlsx, read_only=True, data_only=True)
    ws = wb.active

    hdr: list = []
    for row in ws.iter_rows(min_row=1, max_row=1, values_only=True):
        hdr = list(row)

    def norm_cell(x) -> str:
        if x is None:
            return ""
        return str(x).strip()

    idx_cat = hdr.index("Категория")
    idx_typ = hdr.index("Тип, марка")

    seen: set[tuple[str, str]] = set()
    pairs: list[tuple[str, str]] = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        vals = list(row)
        if len(vals) <= max(idx_cat, idx_typ):
            continue
        cat = norm_cell(vals[idx_cat]) or "_Без_категории"
        typ = norm_cell(vals[idx_typ])
        if not typ:
            continue
        key = (cat, typ)
        if key in seen:
            continue
        seen.add(key)
        pairs.append(key)
    wb.close()

    for cat, typ in pairs:
        folder = base / sanitize(cat) / sanitize(typ)
        folder.mkdir(parents=True, exist_ok=True)

    systems = 0
    for cat_dir in base.iterdir():
        if not cat_dir.is_dir():
            continue
        for typ_dir in cat_dir.iterdir():
            if typ_dir.is_dir():
                ensure_system_subdirs(typ_dir)
                systems += 1

    report = {
        "excel": str(xlsx),
        "base": str(base),
        "unique_type_folders": len(pairs),
        "systems_got_standard_subdirs": systems,
        "standard_subdirs": list(STANDARD_SUBDIRS),
        "structure": "база / Категория / Тип, марка / (программы, панельки, ...)",
    }
    if report_json is not None:
        report_json.parent.mkdir(parents=True, exist_ok=True)
        report_json.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def main(argv: list[str]) -> None:
    xlsx = REGISTRY_XLSX
    report = REPORT_JSON
    if "--help" in argv or "-h" in argv:
        print(
            "Использование: bootstrap_object_tree_from_registry_xlsx.py [путь-к.xlsx]\n"
            "Без аргумента берётся REGISTRY_XLSX из начала файла.\n"
            "Корень объекта всегда = родитель .xlsx"
        )
        sys.exit(0)
    if len(argv) >= 2:
        xlsx = Path(argv[1])
    report_data = run(xlsx, report)
    print(json.dumps(report_data, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv)
