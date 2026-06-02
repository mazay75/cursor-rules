# -*- coding: utf-8 -*-
"""Канон имён/наименований вытяжек Ленинградский — из Сводка v1.1."""
from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import openpyxl
from openpyxl.worksheet.worksheet import Worksheet

CANON_XLSX = Path(
    r"E:/CURSOR/WORK_CURSOR/ОБЪЕКТЫ/Ленинградский вокзал/СИСТЕМЫ/вентиляция"
    r"/Сводка_сигналов_вытяжки_Ленинградский_v1.5.xlsx"
)

CANON_GLOB = re.compile(
    r"^Сводка_сигналов_вытяжки_Ленинградский_v(\d+)\.(\d+)\.xlsx$",
    re.I,
)


def resolved_canon_xlsx(canon_path: Path | None = None) -> Path:
    """Предпочтительно `CANON_XLSX`; иначе max `Сводка_…_vX.Y.xlsx` в той же папке (Y≤9)."""
    if canon_path is not None and canon_path.is_file():
        return canon_path
    if CANON_XLSX.is_file():
        return CANON_XLSX
    parent = CANON_XLSX.parent
    best: tuple[int, int] = (-1, -1)
    chosen: Path | None = None
    for f in parent.glob("Сводка_сигналов_вытяжки_Ленинградский_v*.xlsx"):
        m = CANON_GLOB.match(f.name)
        if not m:
            continue
        maj, mino = int(m.group(1)), int(m.group(2))
        if mino > 9:
            continue
        if (maj, mino) > best:
            best = (maj, mino)
            chosen = f
    if chosen is not None:
        return chosen
    raise FileNotFoundError(
        "Канон Сводки не найден: положите "
        f"`{CANON_XLSX.name}` или `Сводка_сигналов_вытяжки_Ленинградский_vX.Y.xlsx` "
        f"в каталог `{parent}` (см. LENINGRAD_EXHAUST_DECISIONS.md)."
    )

MW_RE = re.compile(r"^%MW[\d.]+$", re.I)
MW_BIT_ADDR = re.compile(r"^%MW(\d+)\.(\d+)$", re.I)

# Старые имена → канон (если строка без %MW или для переименования var).
LEGACY_VAR: dict[str, str] = {
    "xRemote": "xStatusRemote",
    "xStatusPower": "xStatusU",
    "xStatusPowerDamps": "xStatusQF_Damps",
    "xStatusQFDamps": "xStatusQF_Damps",
    "xStatusUcontrl": "xStatusUcontr",
    "xStatusKM1": "xStatusKM_Fan1",
    "xStatusTK1": "xStatusTK_Fan1",
    "xStatusDPD1": "xStatusDPD_Fan1",
    "xStatusDamp1": "xStatusDamp_Fan1",
    "xStatusKM2": "xStatusKM_Fan2",
    "xStatusTK2": "xStatusTK_Fan2",
    "xStatusDPD2": "xStatusDPD_Fan2",
    "xStatusDamp2": "xStatusDamp_Fan2",
    "xStatusQFFan1": "xStatusQF_Fan1",
    "xStatusQFFan2": "xStatusQF_Fan2",
    "xPDU_Start_Stop": "xStartStop_PDU",
    "xAlarm_Stop": "xAlarmStop",
    "xBlockStatus": "xStatusBlock",
    "xExternalStart": "xStartStop",
    "xSWFanChoice": "xSwFanChoice",
    "wEH0": "wEH01",
    "wEH1": "wEH11",
    "wEM0": "wEM01",
    "xAlarmFC": "xAlarmFC_Fan1",
}

# Моточасы вентилятора 1 — и для ВВр, и для single-fan (универсальность).
MOTOR_FAN1: dict[str, tuple[str, str]] = {
    "%MW30": ("wEH01", "Моточасы EH (младшее слово), вентилятор 1"),
    "%MW31": ("wEH11", "Моточасы EH (старшее слово), вентилятор 1"),
    "%MW32": ("wEM01", "Минуты EM, вентилятор 1"),
}
MOTOR_FAN2: dict[str, tuple[str, str]] = {
    "%MW33": ("wEH02", "Моточасы EH (младшее слово), вентилятор 2"),
    "%MW34": ("wEH12", "Моточасы EH (старшее слово), вентилятор 2"),
    "%MW35": ("wEM02", "Минуты EM, вентилятор 2"),
}

FC_VARS = frozenset({"xAlarmFC", "xAlarmFC_Fan1", "xAlarmFC_Fan2", "SP_SpeedFC"})

FC_TYPE_SUFFIX = "(ПЧ)"

DAMP_IO_VARS = frozenset(
    {
        "xStatusQFDamps",
        "xStatusQF_Damps",
        "xStatusPowerDamps",
        "xStatusDamp1",
        "xStatusDamp2",
        "xStatusDamp_Fan1",
        "xStatusDamp_Fan2",
        "xDamp1",
        "xDamp2",
    }
)


@dataclass
class SheetContext:
    dual_fan: bool
    dual_damper: bool
    has_damper: bool
    has_fc: bool


DAMP_MW_NO_IO = frozenset(
    {
        "%MW0.7",
        "%MW1.4",
        "%MW1.9",
        "%MW4.10",
        "%MW4.11",
        "%MW5.5",
    }
)


def _norm_mw(val) -> str | None:
    if not isinstance(val, str):
        return None
    s = val.strip().upper()
    return s if MW_RE.match(s) else None


def _norm_var(var: str | None) -> str | None:
    if not var or not isinstance(var, str):
        return None
    v = var.strip()
    return LEGACY_VAR.get(v, v)


def base_system_type(type_val: str) -> str:
    """«В(ПЧ)» → «В»; «ВВр» без изменений."""
    s = str(type_val or "").strip()
    if s.lower().startswith("тип "):
        s = s[4:].strip()
    if s.endswith(FC_TYPE_SUFFIX):
        return s[: -len(FC_TYPE_SUFFIX)].strip()
    return s


def resolve_system_type(type_val: str, has_fc: bool) -> str:
    """Тип в I2: при ПЧ на схеме — «В(ПЧ)», «ВМО(ПЧ)»; ВВр/Вг без урезания."""
    base = base_system_type(type_val)
    if base in ("ВВр", "Вг"):
        if has_fc and base == "Вг":
            return f"{base}{FC_TYPE_SUFFIX}"
        return base
    if has_fc and base in ("В", "ВМО"):
        return f"{base}{FC_TYPE_SUFFIX}"
    return base


def normalize_folder_type(folder_type: str) -> str:
    """Из имени каталога «тип ВМО …» → «ВМО»; «Вг» — до общего «В»."""
    v = str(folder_type or "").strip()
    if v.startswith("Вг") or v == "Вг":
        return "Вг"
    if v.startswith("ВМО"):
        return "ВМО"
    if v.startswith("ВВр"):
        return "ВВр"
    if v.startswith("В"):
        return "В"
    return base_system_type(v) or "В"


def apply_system_type_fc(main: Worksheet, *, folder_type: str | None = None) -> bool:
    """I1=«Тип:», I2 — с суффиксом (ПЧ) только если на DI есть частотник."""
    current = str(main["I2"].value or "").strip()
    if folder_type:
        base = normalize_folder_type(folder_type)
    else:
        base = base_system_type(current) or "В"
    target = resolve_system_type(base, detect_fc_from_scheme(main))
    main["I1"].value = "Тип:"
    if current != target:
        main["I2"].value = target
        return True
    return False


def _row_before_section(main: Worksheet, section: str) -> int:
    for r in range(1, main.max_row + 1):
        if main.cell(r, 1).value == section:
            return r
    return main.max_row + 1


def _is_module_io_row(main: Worksheet, r: int) -> bool:
    mod = main.cell(r, 4).value
    return isinstance(mod, str) and mod.strip().upper().startswith("A")


def detect_fc_from_scheme(main: Worksheet) -> bool:
    """ПЧ есть только если на схеме (ВХОДЫ/ВЫХОДЫ) есть «АВАРИЯ ПЧ» или xAlarmFC* на DI/DO."""
    hi = _row_before_section(main, "СТАТУСЫ")
    for r in range(1, hi):
        title = main.cell(r, 2).value
        var = main.cell(r, 3).value
        if isinstance(title, str):
            tu = title.upper().replace("  ", " ")
            if "АВАРИЯ ПЧ" in tu or ("ПРЕОБРАЗОВАТЕЛ" in tu and "ЧАСТОТ" in tu):
                if _is_module_io_row(main, r) or main.cell(r, 1).value in ("ВХОДЫ", "ВЫХОДЫ"):
                    return True
        if not isinstance(var, str) or not _is_module_io_row(main, r):
            continue
        canon = _norm_var(var.strip())
        if canon in FC_VARS:
            return True
    return False


PDU_IO_VARS = frozenset({"xStartStop_PDU", "xStartStop_PDU_2"})
SWFAN_IO_VARS = frozenset({"xSwFanChoice"})


def detect_pdu_from_scheme(main: Worksheet) -> tuple[bool, bool]:
    """ПДУ на DI — только физика до секции СТАТУСЫ."""
    has1 = has2 = False
    hi = _row_before_section(main, "СТАТУСЫ")
    for r in range(1, hi):
        var = main.cell(r, 3).value
        if not isinstance(var, str) or not _is_module_io_row(main, r):
            continue
        cv = _norm_var(var.strip())
        if cv == "xStartStop_PDU":
            has1 = True
        if cv == "xStartStop_PDU_2":
            has2 = True
    return has1, has2


def detect_swfan_from_scheme(main: Worksheet) -> bool:
    hi = _row_before_section(main, "СТАТУСЫ")
    for r in range(1, hi):
        var = main.cell(r, 3).value
        if not isinstance(var, str) or not _is_module_io_row(main, r):
            continue
        if _norm_var(var.strip()) in SWFAN_IO_VARS:
            return True
    return False


def detect_damper_from_scheme(main: Worksheet) -> bool:
    """Заслонки — только если на DI/DO есть физика заслонок (до секции СТАТУСЫ)."""
    hi = _row_before_section(main, "СТАТУСЫ")
    for r in range(1, hi):
        var = main.cell(r, 3).value
        if not isinstance(var, str) or not _is_module_io_row(main, r):
            continue
        v = var.strip()
        if v in DAMP_IO_VARS or _norm_var(v) in DAMP_IO_VARS:
            return True
        title = main.cell(r, 2).value
        if isinstance(title, str) and "заслон" in title.lower():
            return True
    return False


def detect_dual_damper_from_scheme(main: Worksheet) -> bool:
    """Две заслонки — только если на DI/DO есть второй привод заслонки."""
    hi = _row_before_section(main, "СТАТУСЫ")
    for r in range(1, hi):
        var = main.cell(r, 3).value
        if not isinstance(var, str) or not _is_module_io_row(main, r):
            continue
        cv = _norm_var(var.strip())
        if cv in ("xStatusDamp2", "xStatusDamp_Fan2", "xDamp2"):
            return True
        title = main.cell(r, 2).value
        if isinstance(title, str) and "заслонк" in title.lower() and "2" in title:
            return True
    return False


def scrub_unresolved_mw_rows(main: Worksheet, resolved: dict[str, tuple[str, str]]) -> int:
    """Снять %MW только с пустых строк **числовых** слов (не %MWx.y) в Уставках/Командах."""
    n = 0
    section: str | None = None
    for r in range(1, main.max_row + 1):
        if _is_section_header(main, r):
            section = str(main.cell(r, 1).value).strip().upper()
            continue
        if section not in ("УСТАВКИ", "КОМАНДЫ"):
            continue
        mw = _norm_mw(main.cell(r, 6).value)
        if not mw or mw in resolved:
            continue
        if MW_BIT_ADDR.match(mw):
            continue
        if main.cell(r, 2).value or main.cell(r, 3).value:
            continue
        main.cell(r, 6).value = None
        main.cell(r, 7).value = None
        if main.cell(r, 1).value is not None:
            main.cell(r, 1).value = None
            n += 1
    return n


def _is_section_header(main: Worksheet, row: int) -> bool:
    val = main.cell(row, 1).value
    if not val or not isinstance(val, str):
        return False
    return val.strip().upper() in {
        "ВХОДЫ",
        "ВЫХОДЫ",
        "СТАТУСЫ",
        "АВАРИИ",
        "УСТАВКИ",
        "КОМАНДЫ",
    }


def strip_absent_equipment(main: Worksheet, ctx: SheetContext) -> int:
    """Снять var/текст ПЧ и заслонок, если их нет на схеме (физика DI/DO)."""
    n = 0
    if not ctx.has_fc:
        for r in range(1, main.max_row + 1):
            var = main.cell(r, 3).value
            mw = _norm_mw(main.cell(r, 6).value)
            var_s = _norm_var(str(var).strip()) if isinstance(var, str) else None
            clear = var_s in FC_VARS or mw in FC_ONLY_MW
            if clear and (main.cell(r, 2).value or main.cell(r, 3).value):
                main.cell(r, 2).value = None
                main.cell(r, 3).value = None
                n += 1
    if not ctx.dual_damper:
        for r in range(1, main.max_row + 1):
            var = main.cell(r, 3).value
            if not isinstance(var, str):
                continue
            v = var.strip()
            if v in DAMP_IO_VARS or _norm_var(v) in DAMP_IO_VARS:
                if main.cell(r, 2).value or main.cell(r, 3).value:
                    main.cell(r, 2).value = None
                    main.cell(r, 3).value = None
                    n += 1
    has_pdu1, has_pdu2 = detect_pdu_from_scheme(main)
    if not has_pdu1:
        for r in range(1, main.max_row + 1):
            var = main.cell(r, 3).value
            mw = _norm_mw(main.cell(r, 6).value)
            var_s = _norm_var(str(var).strip()) if isinstance(var, str) else None
            if var_s == "xStartStop_PDU" or mw == "%MW0.9":
                if main.cell(r, 2).value or main.cell(r, 3).value:
                    main.cell(r, 2).value = None
                    main.cell(r, 3).value = None
                    n += 1
    if not has_pdu2:
        for r in range(1, main.max_row + 1):
            var = main.cell(r, 3).value
            mw = _norm_mw(main.cell(r, 6).value)
            var_s = _norm_var(str(var).strip()) if isinstance(var, str) else None
            if var_s == "xStartStop_PDU_2" or mw == "%MW0.12":
                if main.cell(r, 2).value or main.cell(r, 3).value:
                    main.cell(r, 2).value = None
                    main.cell(r, 3).value = None
                    n += 1
    if not detect_swfan_from_scheme(main):
        for r in range(1, main.max_row + 1):
            var = main.cell(r, 3).value
            mw = _norm_mw(main.cell(r, 6).value)
            var_s = _norm_var(str(var).strip()) if isinstance(var, str) else None
            if var_s == "xSwFanChoice" or mw == "%MW0.11":
                if main.cell(r, 2).value or main.cell(r, 3).value:
                    main.cell(r, 2).value = None
                    main.cell(r, 3).value = None
                    n += 1
    return n


@lru_cache(maxsize=16)
def load_canon_rows(path: str) -> tuple[dict[str, list[tuple[str, str]]], dict[str, tuple[str, str]]]:
    """mw → [(var, title), …]; var → (title, mw) — последняя запись var побеждает."""
    fp = Path(path)
    if not fp.is_file():
        raise FileNotFoundError(f"канон не найден: {fp}")
    wb = openpyxl.load_workbook(fp, data_only=True)
    ws = wb[wb.sheetnames[0]]
    by_mw: dict[str, list[tuple[str, str]]] = {}
    by_var: dict[str, tuple[str, str]] = {}
    for r in range(2, ws.max_row + 1):
        var = ws.cell(r, 1).value
        title = ws.cell(r, 2).value
        mw = _norm_mw(ws.cell(r, 3).value)
        if not var or not mw:
            continue
        var_s = str(var).strip()
        title_s = str(title or "").strip()
        by_mw.setdefault(mw, []).append((var_s, title_s))
        by_var[var_s] = (title_s, mw)
    wb.close()
    return by_mw, by_var


def detect_context(main: Worksheet) -> SheetContext:
    dual_fan = False
    type_val = str(main["I2"].value or "").strip()
    if base_system_type(type_val) in ("ВВр", "Вг"):
        dual_fan = True

    fan2_mw = {"%MW1.5", "%MW1.6", "%MW1.7", "%MW1.8", "%MW1.9", "%MW33", "%MW34", "%MW35"}
    fan2_vars = {
        "xStatusQF_Fan2",
        "xStatusTK_Fan2",
        "xStatusKM_Fan2",
        "xStatusDPD_Fan2",
        "xStatusDamp_Fan2",
        "xAlarmFan2",
        "xAlarmQF_Fan2",
        "xAlarmTK_Fan2",
        "xAlarmKM_Fan2",
        "xAlarmDPD_Fan2",
        "xAlarmDamp_Fan2",
        "xAlarmFC_Fan2",
        "wEH02",
        "wEH12",
        "wEM02",
        "xFan2",
    }

    for r in range(1, main.max_row + 1):
        mw = _norm_mw(main.cell(r, 6).value)
        var = main.cell(r, 3).value
        var_s = str(var).strip() if isinstance(var, str) else ""
        if var_s in fan2_vars:
            dual_fan = True
        if mw in fan2_mw and var_s:
            dual_fan = True

    has_fc = detect_fc_from_scheme(main)
    has_damper = detect_damper_from_scheme(main)
    dual_damper = has_damper and detect_dual_damper_from_scheme(main)

    return SheetContext(
        dual_fan=dual_fan,
        dual_damper=dual_damper,
        has_damper=has_damper,
        has_fc=has_fc,
    )


FC_ONLY_MW = frozenset({"%MW4.9", "%MW5.4", "%MW13"})


def resolve_mw(mw: str, ctx: SheetContext, by_mw: dict[str, list[tuple[str, str]]]) -> tuple[str, str] | None:
    if mw in MOTOR_FAN1:
        return MOTOR_FAN1[mw]
    if ctx.dual_fan and mw in MOTOR_FAN2:
        return MOTOR_FAN2[mw]

    if not ctx.has_fc and mw in FC_ONLY_MW:
        return None

    if mw == "%MW4.11":
        if ctx.dual_damper:
            return ("xAlarmQF_Damps", "Автомат заслонок не включен")
        return ("xAlarmQF_Damp1", "Автомат заслонки не включен")

    if mw == "%MW0.10":
        return ("xStatusBlock", "Сблокировка")

    options = by_mw.get(mw)
    if not options:
        return None
    if len(options) == 1:
        return options[0]

    # Несколько var на одном MW — fan1 моточасы предпочтительны.
    for var, title in options:
        if var in ("wEH01", "wEH11", "wEM01"):
            return var, title
    return options[0]


FAN2_ONLY_MW = frozenset(
    {
        "%MW1.5",
        "%MW1.6",
        "%MW1.7",
        "%MW1.8",
        "%MW1.9",
        "%MW33",
        "%MW34",
        "%MW35",
        "%MW5.0",
        "%MW5.1",
        "%MW5.2",
        "%MW5.3",
        "%MW5.4",
        "%MW5.5",
        "%MW5.6",
    }
)


def build_resolved_map(ctx: SheetContext, canon_path: Path | None = None) -> dict[str, tuple[str, str]]:
    by_mw, _ = load_canon_rows(str(resolved_canon_xlsx(canon_path)))
    out: dict[str, tuple[str, str]] = {}
    for mw in by_mw:
        if not ctx.dual_fan and mw in FAN2_ONLY_MW:
            continue
        if not ctx.has_fc and mw in FC_ONLY_MW:
            continue
        if not ctx.has_damper and mw in DAMP_MW_NO_IO:
            continue
        resolved = resolve_mw(mw, ctx, by_mw)
        if resolved:
            out[mw] = resolved
    out.update(MOTOR_FAN1)
    if ctx.dual_fan:
        out.update(MOTOR_FAN2)
    return out


def build_var_title_map(
    resolved: dict[str, tuple[str, str]],
    by_var: dict[str, tuple[str, str]],
    ctx: SheetContext,
) -> dict[str, str]:
    titles: dict[str, str] = {}
    for var, (title, _) in by_var.items():
        if var in FC_VARS and not ctx.has_fc:
            continue
        titles[var] = title
    for var, title in resolved.values():
        titles[var] = title
    return titles


def _io_has_var(main: Worksheet, var: str) -> bool:
    hi = _row_before_section(main, "СТАТУСЫ")
    target = _norm_var(var)
    for r in range(1, hi):
        raw = main.cell(r, 3).value
        if not isinstance(raw, str) or not _is_module_io_row(main, r):
            continue
        if _norm_var(raw.strip()) == target:
            return True
    return False


def _fill_empty_mw_from_io(main: Worksheet, resolved: dict[str, tuple[str, str]], stats: dict[str, int]) -> None:
    """Пустая MW-строка в шаблоне — заполнить, если var есть на DI/DO (напр. %MW0.12 / ПДУ 2)."""
    for r in range(1, main.max_row + 1):
        mw = _norm_mw(main.cell(r, 6).value)
        if not mw or mw not in resolved:
            continue
        if main.cell(r, 3).value or main.cell(r, 2).value:
            continue
        exp_var, exp_title = resolved[mw]
        if not _io_has_var(main, exp_var):
            continue
        main.cell(r, 2).value = exp_title
        main.cell(r, 3).value = exp_var
        stats["mw_var"] += 1
        stats["mw_title"] += 1


def apply_exhaust_canon(
    main: Worksheet,
    *,
    canon_path: Path | None = None,
    folder_type: str | None = None,
) -> dict[str, int]:
    """Применить канон v1.1 к основному листу. Возвращает счётчики правок."""
    by_mw_raw, by_var = load_canon_rows(str(resolved_canon_xlsx(canon_path)))
    ctx = detect_context(main)
    stats = {"mw_var": 0, "mw_title": 0, "var_rename": 0, "var_title": 0, "strip": 0, "type_fc": 0}
    stats["strip"] = strip_absent_equipment(main, ctx)
    if apply_system_type_fc(main, folder_type=folder_type):
        stats["type_fc"] = 1
        ctx = detect_context(main)
    resolved = build_resolved_map(ctx, canon_path)
    var_titles = build_var_title_map(resolved, by_var, ctx)
    stats["strip"] += scrub_unresolved_mw_rows(main, resolved)

    # 1) Строки с %MW — источник истины по адресу.
    for r in range(1, main.max_row + 1):
        mw = _norm_mw(main.cell(r, 6).value)
        if mw and mw not in resolved:
            if mw in FC_ONLY_MW and not ctx.has_fc and (main.cell(r, 2).value or main.cell(r, 3).value):
                main.cell(r, 2).value = None
                main.cell(r, 3).value = None
                stats["strip"] += 1
            continue
        if not mw or mw not in resolved:
            continue
        cur_var = main.cell(r, 3).value
        cur_title = main.cell(r, 2).value
        exp_var, exp_title = resolved[mw]
        if not cur_var and not cur_title:
            main.cell(r, 2).value = exp_title
            main.cell(r, 3).value = exp_var
            stats["mw_var"] += 1
            stats["mw_title"] += 1
            continue
        if cur_var != exp_var:
            main.cell(r, 3).value = exp_var
            stats["mw_var"] += 1
        if (cur_title or "") != exp_title:
            main.cell(r, 2).value = exp_title
            stats["mw_title"] += 1

    _fill_empty_mw_from_io(main, resolved, stats)

    # 2) Все строки с var — канон. имя и текст (DI/DO и дубли).
    for r in range(1, main.max_row + 1):
        raw = main.cell(r, 3).value
        if not raw or not isinstance(raw, str):
            continue
        raw = raw.strip()
        if raw.startswith("%"):
            continue
        canon_var = _norm_var(raw)
        if canon_var in FC_VARS and not ctx.has_fc:
            if main.cell(r, 2).value or main.cell(r, 3).value:
                main.cell(r, 2).value = None
                main.cell(r, 3).value = None
                stats["strip"] += 1
            continue
        if canon_var != raw:
            main.cell(r, 3).value = canon_var
            stats["var_rename"] += 1
        if canon_var in FC_VARS and not ctx.has_fc:
            continue
        if canon_var in var_titles:
            exp_title = var_titles[canon_var]
            if (main.cell(r, 2).value or "") != exp_title:
                main.cell(r, 2).value = exp_title
                stats["var_title"] += 1

    return stats
