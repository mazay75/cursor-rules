# -*- coding: utf-8 -*-
"""
Переименование корня 4diac-проекта в ZIP: V1i/ → V7i/, V1i.sys → V7i.sys,
System/Application Name в *.sys, <name> в .project.

Не трогает имена SubApp/FB/типов — только корень Eclipse/FORTE.
"""
from __future__ import annotations

import io
import re
import zipfile
from datetime import date
from pathlib import Path


def _rebrand_sys_xml(text: str, new_name: str, src_name: str, remarks: str) -> str:
    text = text.replace(f'<System Name="{src_name}"', f'<System Name="{new_name}"', 1)
    text = text.replace(
        f'<Application Name="{src_name}"',
        f'<Application Name="{new_name}"',
        1,
    )
    today = date.today().isoformat()
    block = (
        f'\t<VersionInfo Version="2.0" Author="SERGSYSTH" Date="{today}" '
        f'Remarks="{remarks}">\n\t</VersionInfo>\n'
    )
    # после последнего VersionInfo перед Application
    marker = f'\t<Application Name="{new_name}"'
    if marker not in text:
        raise ValueError("Application block not found after rename")
    idx = text.index(marker)
    text = text[:idx] + block + text[idx:]
    return text


def _rebrand_project_xml(text: str, new_name: str) -> str:
    return re.sub(r"<name>[^<]+</name>", f"<name>{new_name}</name>", text, count=1)


def rebrand_zip(
    src_zip: Path,
    dst_zip: Path,
    *,
    src_root: str = "V1i",
    new_root: str,
    version_remarks: str,
) -> None:
    if dst_zip.exists():
        raise FileExistsError(dst_zip)
    if new_root == src_root:
        raise ValueError("new_root must differ from src_root")

    src_sys = f"{src_root}/{src_root}.sys"
    new_sys = f"{new_root}/{new_root}.sys"
    src_project = f"{src_root}/.project"

    with zipfile.ZipFile(src_zip, "r") as zin:
        out_buf = io.BytesIO()
        with zipfile.ZipFile(out_buf, "w", zipfile.ZIP_DEFLATED) as zout:
            for info in zin.infolist():
                old_name = info.filename
                if not old_name.startswith(f"{src_root}/"):
                    raise ValueError(f"unexpected zip path: {old_name}")
                new_name = new_root + old_name[len(src_root) :]
                if new_name.endswith(f"/{src_root}.sys"):
                    new_name = f"{new_root}/{new_root}.sys"
                data = zin.read(old_name)
                if old_name == src_sys or old_name.endswith(f"/{src_root}.sys"):
                    text = data.decode("utf-8")
                    text = _rebrand_sys_xml(
                        text, new_root, src_root, version_remarks
                    )
                    data = text.encode("utf-8")
                elif old_name == src_project:
                    text = data.decode("utf-8")
                    text = _rebrand_project_xml(text, new_root)
                    data = text.encode("utf-8")
                zout.writestr(new_name, data, compress_type=zipfile.ZIP_DEFLATED)
        out_buf.seek(0)
        dst_zip.write_bytes(out_buf.read())


def main() -> None:
    base = Path(
        r"E:\CURSOR\WORK_CURSOR\ОБЪЕКТЫ\Ленинградский вокзал\СИСТЕМЫ\вентиляция\историческая часть\тип В"
    )
    src = base / "ШСАУ-В1и" / "программы" / "V1i_v2.0.zip"
    targets = [
        ("ШСАУ-В2и", "V2i"),
        ("ШСАУ-В3и", "V3i"),
        ("ШСАУ-В7и", "V7i"),
        ("ШСАУ-В8и", "V8i"),
        ("ШСАУ-В9и", "V9i"),
    ]
    for cab, root in targets:
        prog = base / cab / "программы"
        old_v19 = prog / f"{root}_v1.9.zip"
        dst = prog / f"{root}_v2.0.zip"
        if old_v19.exists():
            old_v19.unlink()
        if dst.exists():
            dst.unlink()
        rebrand_zip(
            src,
            dst,
            new_root=root,
            version_remarks=f"Клон V1i_v2.0: корень и System/Application → {root}",
        )
        print("OK", dst)


if __name__ == "__main__":
    main()
