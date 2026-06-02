# -*- coding: utf-8 -*-
"""Клон программы 4diac из эталона ШСАУ-В1.8.1 (V1_8_1) для шкафов типа В без ПЧ,
у которых программы нет. Тип В без ПЧ, вариант А (FC обезврежен через YAML, как V7i).
Структура копируется как у сиблингов: программы/Vxxx_v1.0/Vxxx/..., bcbase3.bin, Vxxx_v2.0.zip.

АССЕТ СКИЛЛА leningrad-scheme-is-source-of-truth. Для переиспользования отредактируй
TARGETS (шкаф -> код системы) и при необходимости TPL_CAB/TPL_CODE (эталон).
Запуск: clone_program_4diac.py            — все TARGETS;
        clone_program_4diac.py <КОД>      — пилот по одному коду (напр. V1_7_1).
Перед батчем — пилот на одном шкафе и проверка (System/From=код, токен эталона=0, FC на месте).
"""
import sys, io, re, shutil, subprocess
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

VENT = Path(r'E:\CURSOR\WORK_CURSOR\ОБЪЕКТЫ\Ленинградский вокзал\СИСТЕМЫ\вентиляция')
DATE = '2026-06-01'

# целевые шкафы: cab -> код системы
TARGETS = {
    'ШСАУ-В1.7.1': 'V1_7_1',
    'ШСАУ-В1.7.2': 'V1_7_2',
    'ШСАУ-В3.5':   'V3_5',
    'ШСАУ-В3.6':   'V3_6',
    'ШСАУ-В19':    'V19',
}
TPL_CAB = 'ШСАУ-В1.8.1'
TPL_CODE = 'V1_8_1'

ONLY = sys.argv[1] if len(sys.argv) > 1 else None  # имя кода для пилота

def cab_dir(cab):
    ds = [p for p in VENT.rglob('*') if p.is_dir() and p.name == cab]
    return ds[0] if ds else None

def _ver(n):
    m = re.search(r'_v(\d+)\.(\d+)', n)
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)

def latest_ioshnik(cab):
    fs = [p for p in VENT.rglob('перечень сигналов*.xlsx')
          if cab in p.parts and not p.name.startswith('~$')]
    return max(fs, key=lambda f: _ver(f.name)).name if fs else '(нет ИОшника)'

tpl_prog = cab_dir(TPL_CAB) / 'программы'
tpl_v10 = tpl_prog / f'{TPL_CODE}_v1.0'
tpl_bin = tpl_prog / 'bcbase3.bin'
assert tpl_v10.is_dir(), tpl_v10
assert tpl_bin.is_file(), tpl_bin

def clone(cab, code):
    dst_prog = cab_dir(cab) / 'программы'
    dst_v10 = dst_prog / f'{code}_v1.0'
    if dst_v10.exists():
        raise FileExistsError(dst_v10)
    # 1) copytree
    shutil.copytree(tpl_v10, dst_v10)
    # 2) rename inner project folder
    (dst_v10 / TPL_CODE).rename(dst_v10 / code)
    inner = dst_v10 / code
    # 3) rename .sys
    (inner / f'{TPL_CODE}.sys').rename(inner / f'{code}.sys')
    # 4) rename README
    for rd in list(dst_v10.glob('README_*')):
        rd.rename(dst_v10 / rd.name.replace(TPL_CODE, code))
    # 5) token replace in .sys/.project/README
    ioshnik = latest_ioshnik(cab)
    sysf = inner / f'{code}.sys'
    for f in [sysf, inner / '.project'] + list(dst_v10.glob('README_*')):
        t = f.read_text(encoding='utf-8', errors='replace')
        t = t.replace(TPL_CODE, code)
        f.write_text(t, encoding='utf-8', newline='\n')
    # 6) append VersionInfo entry in .sys (after replace, so origin note stays correct)
    t = sysf.read_text(encoding='utf-8', errors='replace')
    note = (f'\t<VersionInfo Version="2.0" Author="SERGSYSTH" Date="{DATE}" '
            f'Remarks="Создано для {cab}: клон эталона {TPL_CAB} (тип В без ПЧ, как V7i); '
            f'FC обезврежен через YAML; IO по {ioshnik}">\n\t</VersionInfo>\n')
    t = re.sub(r'(\n)(\t<Application Name=)', r'\1' + note + r'\2', t, count=1)
    sysf.write_text(t, encoding='utf-8', newline='\n')
    # 7) bcbase3.bin
    shutil.copy2(tpl_bin, dst_prog / 'bcbase3.bin')
    # 8) zip via tar (root = code/)
    zip_path = dst_prog / f'{code}_v2.0.zip'
    if zip_path.exists():
        raise FileExistsError(zip_path)
    r = subprocess.run(['tar.exe', '-a', '-c', '-f', str(zip_path), '-C', str(dst_v10), code],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError('tar failed: ' + r.stderr)
    # verify
    froms = set(re.findall(r'From="([^".]+)\.', sysf.read_text(encoding='utf-8', errors='replace')))
    sysn = re.findall(r'<System Name="([^"]+)"', sysf.read_text(encoding='utf-8', errors='replace'))
    return dict(cab=cab, code=code, ioshnik=ioshnik, froms=sorted(froms),
                sysname=sysn, zip=zip_path.name, zip_size=zip_path.stat().st_size,
                token_left_in_sys=sysf.read_text(encoding='utf-8', errors='replace').count(TPL_CODE))

for cab, code in TARGETS.items():
    if ONLY and code != ONLY:
        continue
    res = clone(cab, code)
    print(f'[OK] {cab} -> {code}')
    print(f'     System={res["sysname"]} From={res["froms"]} token_{TPL_CODE}_left={res["token_left_in_sys"]}')
    print(f'     zip={res["zip"]} ({res["zip_size"]} b) | IOшник={res["ioshnik"]}')
print('DONE')
