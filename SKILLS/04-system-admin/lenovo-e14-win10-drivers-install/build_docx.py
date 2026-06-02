# -*- coding: utf-8 -*-
"""One-off: build INSTALL_DRIVERS_WIN10_Lenovo_E14.docx. Run: python build_docx.py"""
from pathlib import Path

from docx import Document
from docx.shared import Pt

HERE = Path(__file__).resolve().parent
OUT = HERE / "INSTALL_DRIVERS_WIN10_Lenovo_E14.docx"


def main() -> None:
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)

    doc.add_heading("Установка драйверов: Lenovo ThinkPad E14 Gen 6, Windows 10", 0)
    doc.add_paragraph(
        "Документ по итогам настройки: образ Windows 10, Intel Ethernet (VEN_8086&DEV_550B, I219), "
        "Wi‑Fi Intel, CAB из каталога Microsoft, pnputil. Модель: ThinkPad E14 Gen 6 (21M7/21M8)."
    )

    doc.add_heading("1. Подготовка", level=1)
    doc.add_paragraph("На системном диске используйте папку C:\\Drivers. Скопируйте туда:")
    for t in (
        "MUC_Intel_Net_Driver_Update_24.20.0.4_Win10.cab (проводной Intel) из E:\\CURSOR\\Ethernet_Win10_Intel_I219 или со флешки;",
        "при необходимости MUC_Intel_WiFi_net_*.cab из E:\\CURSOR\\E14_Win10_NetworkDrivers_staging;",
        "установщики Lenovo из E:\\CURSOR\\Lenovo_ThinkPad_E14_Gen6_21M700AGIG_W10;",
        "текстовые шаги из E:\\CURSOR\\LAN_Wired_Ethernet_Win10 (README_RU_МОИ_КОМАНДЫ.txt, CMD_ШАГ2, CMD_ШАГ3).",
    ):
        doc.add_paragraph(t, style="List Bullet")

    doc.add_heading("2. Командная строка от администратора", level=1)
    doc.add_paragraph(
        "Пуск → введите cmd → правый клик по «Командная строка» → «Запуск от имени администратора» → Да."
    )

    doc.add_heading("3. Wi‑Fi Intel (CAB)", level=1)
    doc.add_paragraph("Распаковка в отдельную папку (пример unpacked):")
    doc.add_paragraph(
        'mkdir C:\\Drivers\\unpacked 2>nul & expand "C:\\Drivers\\MUC_Intel_WiFi_net_23.60.0.10.cab" -F:* C:\\Drivers\\unpacked',
        style="Intense Quote",
    )
    doc.add_paragraph("Установка:")
    doc.add_paragraph(
        'pnputil /add-driver "C:\\Drivers\\unpacked\\*.inf" /subdirs /install',
        style="Intense Quote",
    )
    doc.add_paragraph(
        "В выводе могут быть Netwtw08.INF, Netwtw6e.INF — это Wi‑Fi. Перезагрузка."
    )

    doc.add_heading("4. Проводной Ethernet Intel (I219)", level=1)
    doc.add_paragraph(
        "Отдельная папка C:\\Drivers\\LAN_unpacked. Используйте CAB без слова WiFi в имени "
        "(MUC_Intel_Net_Driver_Update_...Win10.cab)."
    )
    doc.add_paragraph("Очистка старой распаковки:")
    doc.add_paragraph("rmdir /s /q C:\\Drivers\\LAN_unpacked", style="Intense Quote")
    doc.add_paragraph("Распаковка:")
    doc.add_paragraph(
        'mkdir C:\\Drivers\\LAN_unpacked 2>nul & expand "C:\\Drivers\\MUC_Intel_Net_Driver_Update_24.20.0.4_Win10.cab" -F:* C:\\Drivers\\LAN_unpacked',
        style="Intense Quote",
    )
    doc.add_paragraph(
        "Проверка: команда dir /b C:\\Drivers\\LAN_unpacked\\*.inf — для RJ‑45 ожидаются INF вида e1d*.inf / e1r*.inf. "
        "Если в списке одни netwtw*.inf — в C:\\Drivers лежит не тот CAB (часто перепутан с Wi‑Fi)."
    )
    doc.add_paragraph("Установка:")
    doc.add_paragraph(
        'pnputil /add-driver "C:\\Drivers\\LAN_unpacked\\*.inf" /subdirs /install',
        style="Intense Quote",
    )
    doc.add_paragraph("Перезагрузка.")

    doc.add_heading("5. Если CAB Intel с сайта не качается (403)", level=1)
    doc.add_paragraph(
        "Скачайте в браузере ZIP «Intel Network Adapter Driver for Windows 10» (страница Intel, загрузка 18293), "
        "распакуйте и в Диспетчере устройств укажите папку с INF (часто внутри архива PRO1000\\Winx64 для x64)."
    )

    doc.add_heading("6. Звук и остальные устройства", level=1)
    doc.add_paragraph(
        "Пример: Lenovo …\\03_Audio\\ — запуск соответствующего EXE от администратора. "
        "Далее при наличии сети — Центр обновления Windows или Lenovo System Update."
    )

    doc.add_heading("7. Примечания", level=1)
    doc.add_paragraph("Расширение драйверного архива: .cab (не .cap). На NTFS регистр имени Drivers обычно не важен.")

    doc.save(str(OUT))
    print("Written:", OUT)


if __name__ == "__main__":
    main()
