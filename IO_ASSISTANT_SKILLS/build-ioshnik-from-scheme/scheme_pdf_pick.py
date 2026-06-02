# -*- coding: utf-8 -*-
"""
Выбор PDF схемы в подкаталоге шкафа («схемы, чертежи» / «Схемы-чертежи» и т.п.).

Правило (Ленинградский вокзал, договорённость 2026-05-31):

1. Есть **версионный** PDF (``…_vX.Y.pdf``) — при любой смеси с «плоскими» именами
   всегда работаем по **версионному**; если версионных **несколько** — у **максимальной**
   пары ``(X, Y)`` по канону (Y — одна цифра в имени).
2. **Нет ни одного** PDF с суффиксом ``_vX.Y``:
   - в папке **один** файл — берём его для перечня / YAML / логики сравнения;
   - в папке **два и больше** «плоских» — берём детерминированно по ``name.lower()``
     (лучше поправить поставку схем).
3. В отчётах и чеклистах: если в п.2 использован только «плоский» набор — пометка
   **«нет схемы с суффиксом версии»** для ручной проверки заказчиком.

Теги см. ``SchemePick.tag``; человекочитаемые примечания — ``SchemePick.checklist_notes``.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

SCHEME_DIR_NAMES = (
    "схемы, чертежи",
    "Схемы, чертежи",
    "Схемы-чертежи",
    "схемы-чертежи",
)

VER_STEM = re.compile(r"_v(\d+)\.(\d+)$", re.IGNORECASE)


def find_scheme_dir(cabinet: Path) -> Path | None:
    """Первая существующая папка схем под шкафом ``cabinet``, иначе ``None``."""
    for nm in SCHEME_DIR_NAMES:
        d = cabinet / nm
        if d.is_dir():
            return d
    return None


def _version_tuple(stem: str) -> tuple[int, int] | None:
    m = VER_STEM.search(stem)
    if not m:
        return None
    return int(m.group(1)), int(m.group(2))


def is_versioned_pdf(p: Path) -> bool:
    return _version_tuple(p.stem) is not None


def version_sort_key(p: Path) -> tuple[int, int]:
    t = _version_tuple(p.stem)
    return t if t else (-1, -1)


_NOTE_NO_VERSIONED_SINGLE = (
    "Нет PDF с суффиксом _vX.Y в папке схем (один файл без суффикса) — "
    "ручная проверка; для автосборки использован этот PDF."
)
_NOTE_NO_VERSIONED_MULTI = (
    "Нет PDF с суффиксом _vX.Y; в папке несколько PDF без суффикса — "
    "ручная проверка; выбран файл детерминированно по имени."
)


@dataclass(frozen=True)
class SchemePick:
    """Результат выбора PDF для схемы шкафа."""

    path: Path
    tag: str
    checklist_notes: tuple[str, ...] = ()


def pick_scheme_pdf(scheme_dir: Path) -> SchemePick:
    """
    Выбрать PDF и вернуть ``SchemePick``.

    Теги: ``pair_mixed`` | ``pair_only_versioned`` | ``only_versioned`` |
    ``only_no_suffix`` | ``multi_no_suffix``.
    """
    pdfs = [p for p in scheme_dir.glob("*.pdf") if p.is_file()]
    if not pdfs:
        raise FileNotFoundError(f"Нет PDF в {scheme_dir}")
    v = [p for p in pdfs if is_versioned_pdf(p)]
    u = [p for p in pdfs if not is_versioned_pdf(p)]
    n = len(pdfs)

    if n == 1:
        p = pdfs[0]
        if v:
            return SchemePick(p, "only_versioned", ())
        return SchemePick(p, "only_no_suffix", (_NOTE_NO_VERSIONED_SINGLE,))

    if v:
        v.sort(key=version_sort_key, reverse=True)
        chosen = v[0]
        if u:
            return SchemePick(chosen, "pair_mixed", ())
        return SchemePick(chosen, "pair_only_versioned", ())

    u.sort(key=lambda p: p.name.lower())
    return SchemePick(u[0], "multi_no_suffix", (_NOTE_NO_VERSIONED_MULTI,))
