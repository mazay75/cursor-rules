# -*- coding: utf-8 -*-
"""Чистка ложного ПЧ из ИОшника по СХЕМЕ (тип В/ВМО без частотника).
Канон = В7и/В9и: тип в шапке (ПЧ)→без ПЧ; строки xAlarmFC_*/SP_SpeedFC
ОЧИЩАЮТСЯ (name+var=None), адрес %MW остаётся резервом. Строки НЕ удаляются —
%MW-адресация, границы и merge секций не трогаются.

Использование:
    py -3.12 clean_fc_from_ioshnik.py ШСАУ-В0.13         # один шкаф
    py -3.12 clean_fc_from_ioshnik.py --batch FILE.txt   # список шкафов (по строке)
"""
import re
import sys
import io
import uuid
import shutil
from pathlib import Path
import openpyxl

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

VENT = Path(r'E:\CURSOR\WORK_CURSOR\ОБЪЕКТЫ\Ленинградский вокзал\СИСТЕМЫ\вентиляция')
TMP = Path(r'E:\CURSOR\tmp')

FC_VARS = {'xAlarmFC_Fan1', 'xAlarmFC_Fan2', 'SP_SpeedFC'}
TYPE_RE = re.compile(r'^(ВМО|В)\s*\(\s*ПЧ\s*\)(.*)$')

def latest_ioshnik(cab):
    ps = list(VENT.rglob(cab + '/**/перечень сигналов*.xlsx'))
    ps = [p for p in ps if not p.name.startswith('~$')]
    if not ps:
        return None
    def ver(f):
        m = re.search(r'_v(\d+)\.(\d+)', f.name)
        return (int(m.group(1)), int(m.group(2))) if m else (0, 0)
    return max(ps, key=ver)

def next_version_path(p):
    m = re.search(r'_v(\d+)\.(\d+)\.xlsx$', p.name)
    if not m:
        raise ValueError(f'Нет версии в имени: {p.name}')
    x, y = int(m.group(1)), int(m.group(2))
    y2, x2 = (y + 1, x) if y < 9 else (0, x + 1)
    new_name = p.name[:m.start()] + f'_v{x2}.{y2}.xlsx'
    return p.with_name(new_name)

def clean_workbook(wb):
    """Возвращает список изменений."""
    changes = []
    for ws in wb.worksheets:
        # 1) тип в шапке: (ПЧ) -> без ПЧ  (строки 1-2, любая колонка)
        for r in (1, 2):
            for c in range(1, ws.max_column + 1):
                cell = ws.cell(r, c)
                v = cell.value
                if isinstance(v, str):
                    mm = TYPE_RE.match(v.strip())
                    if mm:
                        new = mm.group(1) + (mm.group(2) or '')
                        new = new.strip()
                        cell.value = new
                        changes.append(f'[{ws.title}] {cell.coordinate}: {v!r}->{new!r}')
        # 2) строки FC: очистить name(col2)+var(col3), адрес оставить
        for r in range(1, ws.max_row + 1):
            var = ws.cell(r, 3).value
            if isinstance(var, str) and var.strip() in FC_VARS:
                old_name = ws.cell(r, 2).value
                ws.cell(r, 2).value = None
                ws.cell(r, 3).value = None
                changes.append(f'[{ws.title}] R{r}: очищен {var!r} (был «{old_name}») — адрес остаётся резервом')
    return changes

def validate(wb):
    issues = []
    for ws in wb.worksheets:
        for r in range(1, ws.max_row + 1):
            for c in range(1, ws.max_column + 1):
                v = ws.cell(r, c).value
                if isinstance(v, str):
                    if v.strip() in FC_VARS:
                        issues.append(f'[{ws.title}] {ws.cell(r,c).coordinate}: остался FC var {v!r}')
                    if '(ПЧ)' in v.replace(' ', ''):
                        issues.append(f'[{ws.title}] {ws.cell(r,c).coordinate}: остался тип ПЧ {v!r}')
                    if 'Авария ПЧ' in v:
                        issues.append(f'[{ws.title}] {ws.cell(r,c).coordinate}: остался текст «Авария ПЧ»')
    return issues

def process(cab):
    src = latest_ioshnik(cab)
    if not src:
        print(f'  ! {cab}: ИОшник не найден')
        return False
    dst = next_version_path(src)
    if dst.exists():
        raise FileExistsError(dst)
    wb = openpyxl.load_workbook(src)
    changes = clean_workbook(wb)
    if not changes:
        print(f'  = {cab}: нечего чистить ({src.name})')
        wb.close()
        return False
    issues = validate(wb)
    if issues:
        print(f'  [FAIL] {cab}: VALIDATE FAILED:')
        for i in issues:
            print('      ', i)
        wb.close()
        raise SystemExit('STOP: validate failed for ' + cab)
    tmp = TMP / f'_wb_atomic_{uuid.uuid4().hex[:8]}.xlsx'
    wb.save(tmp)
    wb.close()
    shutil.move(str(tmp), str(dst))
    print(f'  [OK] {cab}: {src.name} -> {dst.name}  ({len(changes)} правок)')
    for ch in changes:
        print('       ', ch)
    return True

if __name__ == '__main__':
    args = sys.argv[1:]
    if not args:
        print('usage: clean_fc_from_ioshnik.py <ШСАУ-...> | --batch list.txt')
        raise SystemExit(1)
    if args[0] == '--batch':
        cabs = [l.strip() for l in Path(args[1]).read_text(encoding='utf-8').splitlines() if l.strip()]
    else:
        cabs = args
    ok = 0
    for cab in cabs:
        if process(cab):
            ok += 1
    print(f'\nГотово: изменено {ok} из {len(cabs)}')
