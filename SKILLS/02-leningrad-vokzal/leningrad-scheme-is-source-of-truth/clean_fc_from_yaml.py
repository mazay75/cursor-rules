# -*- coding: utf-8 -*-
"""Чистка ложного ПЧ из YAML вентиляции Ленинград (тип В без частотника).
Канон = V7i_v1.9 (очищен, проверен на стенде). Убираем:
  1) SP_SpeedFC из корневого var:
  2) - SP_SpeedFC из forte.var_out
  3) holding13: {var: SP_SpeedFC} -> комментарий «без ЧРП, %MW13 зарезервирован»
  4) - xAlarmFC_Fan1 в forte.var_out: если FC висит на slotN/inK -> канал
     становится xReserve_A3_DIkk (и var переименовывается в слоте); если FC
     нет на DI (Case B) -> строка просто удаляется.
Шапка приводится к канону (4 строки # Система/Шкаф/Объект/Основа), «Основа»
обновляется на свежий перечень. Запись UTF-8 без BOM, LF. Версия vX.(Y+1).

usage: clean_fc_from_yaml.py <ШСАУ-...> [...]  |  --batch list.txt
"""
import re, io, sys, uuid, shutil
from pathlib import Path
import openpyxl  # для имени свежего перечня

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
VENT = Path(r'E:\CURSOR\WORK_CURSOR\ОБЪЕКТЫ\Ленинградский вокзал\СИСТЕМЫ\вентиляция')
TMP = Path(r'E:\CURSOR\tmp')

def _ver(name):
    m = re.search(r'_v(\d+)\.(\d+)', name)
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)

def latest_yaml(cab):
    fs = [p for p in VENT.rglob('*.yml') if cab in p.parts and re.search(r'_v\d+\.\d+\.yml$', p.name)]
    return max(fs, key=lambda f: _ver(f.name)) if fs else None

def latest_ioshnik(cab):
    fs = [p for p in VENT.rglob('перечень сигналов*.xlsx') if cab in p.parts and not p.name.startswith('~$')]
    return max(fs, key=lambda f: _ver(f.name)) if fs else None

def next_yaml_path(p):
    x, y = _ver(p.name)
    y2, x2 = (y + 1, x) if y < 9 else (0, x + 1)
    return p.with_name(re.sub(r'_v\d+\.\d+\.yml$', f'_v{x2}.{y2}.yml', p.name))

def transform(text, cab, ioshnik_name):
    lines = text.splitlines()
    # root key
    root = None
    for l in lines:
        m = re.match(r'^([A-Za-z]\w*):\s*$', l)
        if m:
            root = m.group(1); break
    # object string from old header
    obj = 'Ленинградский вокзал, вентиляция, современная часть, тип В'
    schema = None
    for l in lines[:8]:
        mo = re.search(r'#\s*Объект:\s*(.+)$', l)
        if mo:
            obj = mo.group(1).strip().rstrip('.')
            obj = re.sub(r'\s*\(?\s*ПЧ\s*\)?', '', obj).strip()
        ms = re.search(r'схема\s+(\S+\.pdf)', l)
        if ms:
            schema = ms.group(1)
    osnova = f'перечень сигналов {cab}_{_fmt_ver(ioshnik_name)}.xlsx'
    osnova_line = f'# Основа: {osnova}' + (f'; схема {schema}' if schema else '')
    header = [
        f'# Система: {root}',
        f'# Шкаф: {cab}',
        f'# Объект: {obj}',
        osnova_line,
    ]
    # body = from root key line
    ridx = next(i for i, l in enumerate(lines) if re.match(r'^[A-Za-z]\w*:\s*$', l))
    body = lines[ridx:]

    # detect FC DI channel
    fc_ch = None
    cur_slot = None
    for l in body:
        ms = re.match(r'\s*(slot-?\d+)\s*:', l)
        if ms: cur_slot = ms.group(1)
        mi = re.match(r'\s*(in\d+)\s*:\s*\{\s*var:\s*xAlarmFC_Fan1', l)
        if mi:
            fc_ch = int(re.match(r'in(\d+)', mi.group(1)).group(1))
    reserve_name = f'xReserve_A3_DI{fc_ch:02d}' if fc_ch is not None else None

    out = []
    for l in body:
        # 1) root var SP_SpeedFC
        if re.match(r'\s*SP_SpeedFC\s*:', l):
            continue
        # 2) forte list - SP_SpeedFC
        if re.match(r'\s*-\s*SP_SpeedFC\b', l):
            continue
        # 4) forte list - xAlarmFC_Fan1
        if re.match(r'\s*-\s*xAlarmFC_Fan1\b', l):
            if reserve_name:
                out.append(f'      - {reserve_name}                              # A3/DI{fc_ch}: Резерв (без ЧРП)')
            continue
        # 3) holding13 SP_SpeedFC
        if re.match(r'\s*holding13\s*:\s*\{\s*var:\s*SP_SpeedFC', l):
            out.append('      # holding13: без ЧРП (адрес %MW13 зарезервирован)')
            continue
        # slot in with xAlarmFC -> reserve
        ms = re.match(r'(\s*)(in\d+)\s*:\s*\{\s*var:\s*xAlarmFC_Fan1[^}]*\}', l)
        if ms and reserve_name:
            out.append(f'{ms.group(1)}{ms.group(2)}: {{var: {reserve_name}}}                     # A3/DI{fc_ch}: Резерв (без ЧРП)')
            continue
        out.append(l)

    full = '\n'.join(header + [''] + out) + '\n'
    return full, root

def _fmt_ver(ioshnik_name):
    m = re.search(r'_v(\d+\.\d+)\.xlsx$', ioshnik_name)
    return f'v{m.group(1)}' if m else 'vX.Y'

def validate(text):
    issues = []
    if 'SP_SpeedFC' in text:
        issues.append('остался SP_SpeedFC')
    if 'xAlarmFC_Fan1' in text:
        issues.append('остался xAlarmFC_Fan1')
    if '\r' in text:
        issues.append('CRLF (нужен LF)')
    hdr = [l for l in text.splitlines()[:6] if l.startswith('#')]
    if len(hdr) != 4:
        issues.append(f'шапка не 4 строки (а {len(hdr)})')
    if not re.search(r'holding13', text) is None:
        pass
    return issues

def process(cab):
    src = latest_yaml(cab)
    io_ = latest_ioshnik(cab)
    if not src:
        print(f'  ! {cab}: YAML не найден'); return False
    if not io_:
        print(f'  ! {cab}: перечень не найден'); return False
    dst = next_yaml_path(src)
    if dst.exists():
        raise FileExistsError(dst)
    text = src.read_text(encoding='utf-8')
    new, root = transform(text, cab, io_.name)
    issues = validate(new)
    if issues:
        print(f'  [FAIL] {cab}: {issues}'); raise SystemExit('validate failed ' + cab)
    tmp = TMP / f'_yml_{uuid.uuid4().hex[:8]}.yml'
    tmp.write_bytes(new.encode('utf-8'))  # LF, no BOM
    shutil.move(str(tmp), str(dst))
    print(f'  [OK] {cab}: {src.name} -> {dst.name}  (Основа: {io_.name})')
    return True

if __name__ == '__main__':
    args = sys.argv[1:]
    if not args:
        print('usage: clean_fc_from_yaml.py <ШСАУ-...> | --batch list.txt'); raise SystemExit(1)
    if args[0] == '--batch':
        cabs = [l.strip() for l in Path(args[1]).read_text(encoding='utf-8').splitlines() if l.strip()]
    else:
        cabs = args
    ok = 0
    for c in cabs:
        if process(c): ok += 1
    print(f'\nГотово: {ok} из {len(cabs)}')
