# -*- coding: utf-8 -*-
"""Версии в имени перечня сигналов: _vX.Y, Y = 0…9 только."""
from __future__ import annotations

import re
from pathlib import Path

VER_RE = re.compile(r"_v(\d+)\.(\d+)\.xlsx$", re.I)


def parse_ioshnik_version(filename: str) -> tuple[int, int] | None:
    """Разбор _vX.Y; **Y > 9** — ошибочный/legacy суффикс (v2.10), для авто-latest **None**."""
    m = VER_RE.search(filename)
    if not m:
        return None
    major, minor = int(m.group(1)), int(m.group(2))
    if minor > 9:
        return None
    return major, minor


def latest_version_path(ioshnik_dir: Path, system: str) -> Path:
    """Последняя версия по номеру в имени (не mtime). Только Y ∈ 0…9."""
    pat = f"перечень сигналов {system}_v*.xlsx"
    files = [f for f in ioshnik_dir.glob(pat) if not f.name.startswith("~")]
    if not files:
        raise FileNotFoundError(f"нет перечня для {system} в {ioshnik_dir}")
    best = (-1, -1)
    latest = files[0]
    for f in files:
        ver = parse_ioshnik_version(f.name)
        if ver is None:
            continue
        if ver > best:
            best = ver
            latest = f
    if best == (-1, -1):
        raise FileNotFoundError(f"нет допустимых _vX.Y (Y≤9) для {system} в {ioshnik_dir}")
    return latest


def next_version_path(ioshnik_dir: Path, system: str) -> Path:
    """Следующая версия: v2.9 → v3.0, **никогда** v2.10 / v1.10."""
    src = latest_version_path(ioshnik_dir, system)
    ver = parse_ioshnik_version(src.name)
    if ver is None:
        raise ValueError(f"источник с недопустимой версией: {src.name}")
    major, minor = ver
    if minor >= 9:
        return ioshnik_dir / f"перечень сигналов {system}_v{major + 1}.0.xlsx"
    return ioshnik_dir / f"перечень сигналов {system}_v{major}.{minor + 1}.xlsx"


def next_summary_version_path(current: Path) -> Path:
    """Bump для Сводка_…_vX.Y.xlsx — та же схема 0…9."""
    m = re.search(r"_v(\d+)\.(\d+)(\.xlsx)$", current.name, re.I)
    if not m:
        raise ValueError(f"нет _vX.Y в имени: {current.name}")
    major, minor = int(m.group(1)), int(m.group(2))
    if minor > 9:
        raise ValueError(f"недопустимая версия в имени (Y>9): {current.name}")
    stem = current.name[: m.start()]
    ext = m.group(3)
    if minor >= 9:
        return current.with_name(f"{stem}_v{major + 1}.0{ext}")
    return current.with_name(f"{stem}_v{major}.{minor + 1}{ext}")
