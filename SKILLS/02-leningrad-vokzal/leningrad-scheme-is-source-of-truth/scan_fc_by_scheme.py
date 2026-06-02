# -*- coding: utf-8 -*-
"""Аудит наличия частотника (ПЧ) ПО СХЕМАМ (PDF) для типа В / В(ПЧ).
Истина — только схема. Сравниваем с тем, как помечено в реестре.
Вывод — в UTF-8 файл (терминал ломает кириллицу).
"""
import re
import sys
from pathlib import Path
import openpyxl
import fitz  # PyMuPDF (py -3.12)

REG = Path(r'E:\CURSOR\WORK_CURSOR\ОБЪЕКТЫ\Ленинградский вокзал\таблицы\Реестр_систем_вентиляции_Ленинградский_вокзал_v4.1.xlsx')
VENT = Path(r'E:\CURSOR\WORK_CURSOR\ОБЪЕКТЫ\Ленинградский вокзал\СИСТЕМЫ\вентиляция')
OUT = Path(r'E:\CURSOR\tmp\fc_by_scheme_report.md')

# Маркеры частотника на схеме (EPLAN-экспорт, кириллица)
FC_MARKERS = [
    r'частотн', r'\bПЧ\b', r'АВАРИЯ\s+ПЧ', r'ЧРП', r'преобразоват',
    r'\bVFD\b', r'инвертор', r'Danfoss', r'Веспер', r'Schneider\s+ATV',
    r'\bFC\b', r'регулятор\s+частот',
]

def norm(s):
    s = str(s).strip()
    if not s.startswith('ШСАУ'):
        s = 'ШСАУ-' + s.lstrip('ШСАУ').lstrip('-')
    return s

def find_scheme_pdf(cab):
    """Папка шкафа -> подпапка схем -> самый свежий PDF по _vX.Y."""
    for d in VENT.rglob(cab):
        if not (d.is_dir() and d.name == cab):
            continue
        for sub in d.iterdir():
            if sub.is_dir() and ('хем' in sub.name or 'ертеж' in sub.name):
                pdfs = list(sub.glob('*.pdf')) + list(sub.glob('*.PDF'))
                if not pdfs:
                    continue
                def ver(f):
                    m = re.search(r'_v(\d+)\.(\d+)', f.name)
                    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)
                # уникальные по имени
                uniq = {p.name: p for p in pdfs}
                return max(uniq.values(), key=ver)
    return None

def scheme_text(pdf):
    doc = fitz.open(pdf)
    t = ''
    for i in range(doc.page_count):
        t += doc[i].get_text('text') + '\n'
    npages = doc.page_count
    doc.close()
    return t, npages

def fc_hits(text):
    hits = {}
    for m in FC_MARKERS:
        c = len(re.findall(m, text, re.IGNORECASE))
        if c:
            hits[m] = c
    return hits

# --- registry rows for type В / В(ПЧ) ---
wb = openpyxl.load_workbook(REG, read_only=True)
ws = wb.active
rows = []
for row in ws.iter_rows(min_row=2, values_only=True):
    cab, typ = row[0], row[1]
    if not cab or not typ:
        continue
    t = str(typ)
    if 'ВМО' in t or 'Вг' in t or 'ВВр' in t:
        continue
    if 'В' not in t:
        continue
    rows.append((norm(cab), t))
wb.close()

lines = ['# Частотник по СХЕМАМ (PDF) — тип В / В(ПЧ)', '',
         f'Реестр: `{REG.name}` | строк В/В(ПЧ): {len(rows)}', '',
         '| Шкаф | Реестр (тип) | Реестр=ПЧ? | СХЕМА=ПЧ? | Маркеры на схеме | PDF | Вердикт |',
         '|---|---|---|---|---|---|---|']

mismatches = []
no_pdf = []
for cab, typ in sorted(rows):
    reg_fc = 'ПЧ' in typ
    pdf = find_scheme_pdf(cab)
    if not pdf:
        no_pdf.append(cab)
        lines.append(f'| {cab} | {typ} | {"да" if reg_fc else "нет"} | ? | НЕТ PDF | — | ⚠ нет схемы |')
        continue
    text, npages = scheme_text(pdf)
    hits = fc_hits(text)
    scheme_fc = bool(hits)
    hit_str = ', '.join(f'{k.strip(chr(92)+"b")}×{v}' for k, v in hits.items()) or '—'
    if reg_fc == scheme_fc:
        verdict = 'OK'
    else:
        verdict = f'РАСХОЖДЕНИЕ (реестр={"ПЧ" if reg_fc else "без ПЧ"}, схема={"ПЧ" if scheme_fc else "без ПЧ"})'
        mismatches.append((cab, typ, reg_fc, scheme_fc, hit_str, pdf.name))
    lines.append(f'| {cab} | {typ} | {"да" if reg_fc else "нет"} | {"да" if scheme_fc else "нет"} | {hit_str} | {pdf.name} | {verdict} |')

lines += ['', '## Итоги', '',
          f'- Всего В/В(ПЧ): **{len(rows)}**',
          f'- Без PDF-схемы: **{len(no_pdf)}** {no_pdf if no_pdf else ""}',
          f'- РАСХОЖДЕНИЙ реестр↔схема: **{len(mismatches)}**']
for m in mismatches:
    lines.append(f'  - **{m[0]}** ({m[1]}): реестр={"ПЧ" if m[2] else "без ПЧ"}, схема={"ПЧ" if m[3] else "без ПЧ"}; маркеры: {m[4]}; PDF: {m[5]}')

OUT.write_text('\n'.join(lines), encoding='utf-8')
print('Report written:', OUT)
print('rows:', len(rows), '| no_pdf:', len(no_pdf), '| mismatches:', len(mismatches))
