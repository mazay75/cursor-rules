# -*- coding: utf-8 -*-
"""Аудит ПЧ ПО СХЕМАМ (PDF) для ВСЕХ типов вытяжек, кроме ВВр.
Истина — только схема. Сравниваем с типом в реестре.
Запуск: py -3.12 scan_fc_all_types.py
"""
import re
from pathlib import Path
import openpyxl
import fitz  # PyMuPDF (py -3.12)

REG = Path(r'E:\CURSOR\WORK_CURSOR\ОБЪЕКТЫ\Ленинградский вокзал\таблицы\Реестр_систем_вентиляции_Ленинградский_вокзал_v4.1.xlsx')
VENT = Path(r'E:\CURSOR\WORK_CURSOR\ОБЪЕКТЫ\Ленинградский вокзал\СИСТЕМЫ\вентиляция')
OUT = Path(r'E:\CURSOR\tmp\fc_by_scheme_ALL_report.md')

FC_MARKERS = [r'\bПЧ\b', r'АВАРИЯ\s+ПЧ', r'ПЧ\s*\(НЗ\)', r'частотн',
              r'ЧРП', r'преобразоват\s+частот', r'регулятор\s+частот']

# индекс всех папок-шкафов на диске: имя папки -> Path (берём ту, где есть подпапка схем)
FOLDER_INDEX = {}
for d in VENT.rglob('ШСАУ-*'):
    if d.is_dir():
        FOLDER_INDEX.setdefault(d.name, d)

def candidates(cab):
    """Возможные имена папки/токены из имени шкафа в реестре."""
    s = str(cab).strip()
    cands = [s, s.replace(', ', '_'), s.replace(' ', ''), s.replace(', ', '_').replace(' ', '')]
    toks = re.findall(r'ШСАУ-[^,;]+|[ВВМОвмо0-9._и]+', s)
    return cands

def find_scheme_pdf(cab):
    # 1) точное / нормализованное имя папки
    tried = set()
    names = []
    s = str(cab).strip()
    names += [s, s.replace(', ', '_'), s.replace(', ', '_').replace(' ', ''), s.replace(' ', '')]
    # первый системный токен
    m = re.match(r'(ШСАУ-[^,;\s]+)', s)
    if m:
        names.append(m.group(1))
    folder = None
    for n in names:
        if n in FOLDER_INDEX:
            folder = FOLDER_INDEX[n]; break
    if folder is None:
        # поиск по префиксу первого токена
        if m:
            pref = m.group(1)
            for fn, fp in FOLDER_INDEX.items():
                if fn == pref or fn.startswith(pref + '_') or fn.startswith(pref + ' '):
                    folder = fp; break
    if folder is None:
        return None, None
    for sub in folder.iterdir():
        if sub.is_dir() and ('хем' in sub.name or 'ертеж' in sub.name):
            pdfs = list(sub.glob('*.pdf')) + list(sub.glob('*.PDF'))
            if pdfs:
                uniq = {p.name: p for p in pdfs}
                def ver(f):
                    mm = re.search(r'_v(\d+)\.(\d+)', f.name)
                    return (int(mm.group(1)), int(mm.group(2))) if mm else (0, 0)
                return max(uniq.values(), key=ver), folder.name
    return None, folder.name

def scheme_info(pdf):
    doc = fitz.open(pdf)
    t = ''
    imgs = 0
    for i in range(doc.page_count):
        t += doc[i].get_text('text') + '\n'
        imgs += len(doc[i].get_images())
    doc.close()
    return t, len(t), imgs

def fc_hits(text):
    hits = {}
    for m in FC_MARKERS:
        c = len(re.findall(m, text, re.IGNORECASE))
        if c:
            hits[m] = c
    return hits

def bucket(typ):
    t = str(typ)
    if 'ВВр' in t: return 'ВВр'
    if 'ВМО' in t: return 'ВМО'
    if 'Вг' in t: return 'Вг'
    if 'В' in t: return 'В'
    return '?'

wb = openpyxl.load_workbook(REG, read_only=True)
ws = wb.active
rows = []
for row in ws.iter_rows(min_row=2, values_only=True):
    cab, typ = row[0], row[1]
    if not cab or not typ: continue
    rows.append((str(cab).strip(), str(typ).strip()))
wb.close()

lines = ['# Частотник по СХЕМАМ — ВСЕ типы (кроме ВВр)', '',
         f'Реестр: `{REG.name}`', '',
         '| Шкаф | Тип (реестр) | Реестр=ПЧ | Схема=ПЧ | textchars | img | Маркеры | PDF | Вердикт |',
         '|---|---|---|---|---|---|---|---|---|']
stats = {}
mismatches = []
no_pdf = []
no_text = []
for cab, typ in rows:
    b = bucket(typ)
    if b == 'ВВр':
        continue
    reg_fc = 'ПЧ' in typ
    pdf, folder = find_scheme_pdf(cab)
    if not pdf:
        no_pdf.append((cab, typ))
        lines.append(f'| {cab} | {typ} | {"да" if reg_fc else "нет"} | ? | — | — | НЕТ PDF | — | ⚠ нет схемы |')
        continue
    text, nchars, imgs = scheme_info(pdf)
    if nchars < 500:
        no_text.append((cab, typ, pdf.name, nchars, imgs))
        lines.append(f'| {cab} | {typ} | {"да" if reg_fc else "нет"} | ?(скан) | {nchars} | {imgs} | мало текста | {pdf.name} | ⚠ скан/OCR |')
        continue
    hits = fc_hits(text)
    scheme_fc = bool(hits)
    hit_str = ', '.join(f'{k}×{v}' for k, v in hits.items()) or '—'
    verdict = 'OK' if reg_fc == scheme_fc else f'РАСХОЖД (реестр={"ПЧ" if reg_fc else "В"}, схема={"ПЧ" if scheme_fc else "В"})'
    if reg_fc != scheme_fc:
        mismatches.append((cab, typ, reg_fc, scheme_fc, hit_str, pdf.name))
    stats.setdefault(b, {'with':0,'without':0})
    stats[b]['with' if scheme_fc else 'without'] += 1
    lines.append(f'| {cab} | {typ} | {"да" if reg_fc else "нет"} | {"да" if scheme_fc else "нет"} | {nchars} | {imgs} | {hit_str} | {pdf.name} | {verdict} |')

lines += ['', '## Итоги по типам (по СХЕМЕ)', '']
for b, d in sorted(stats.items()):
    lines.append(f'- **{b}**: с ПЧ = {d["with"]}, без ПЧ = {d["without"]}')
lines += ['', f'- Без PDF: **{len(no_pdf)}**'] + [f'  - {c} | {t}' for c, t in no_pdf]
lines += ['', f'- Скан/мало текста (нужен визуальный просмотр): **{len(no_text)}**'] + [f'  - {c} | {t} | {n} | chars={ch} img={im}' for c,t,n,ch,im in no_text]
lines += ['', f'## РАСХОЖДЕНИЯ реестр↔схема: **{len(mismatches)}**', '']
for m in mismatches:
    lines.append(f'- **{m[0]}** ({m[1]}): реестр={"ПЧ" if m[2] else "В"} → схема={"ПЧ" if m[3] else "БЕЗ ПЧ"}; маркеры: {m[4]}; PDF: {m[5]}')

OUT.write_text('\n'.join(lines), encoding='utf-8')
print('Report:', OUT)
print('rows:', len(rows), 'no_pdf:', len(no_pdf), 'no_text:', len(no_text), 'mismatches:', len(mismatches))
print('stats:', stats)
