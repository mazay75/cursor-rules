---
name: lenovo-e14-win10-drivers-install
description: >-
  Устанавливает и подбирает драйверы для Lenovo ThinkPad E14 Gen 6 (21M7/21M8)
  под Windows 10 x64: проводной Intel Ethernet (VEN_8086&DEV_550B, I219),
  Wi‑Fi Intel (Netwtw*.inf), CAB из каталога Microsoft, pnputil/expand, папка
  C:\Drivers и LAN_unpacked. Различает Wi‑Fi и Ethernet CAB по имени файла.
  Использовать при переносе образа Windows, отсутствии сети, «только Win11»
  на сайте Lenovo, установке драйверов с флешки или E:\CURSOR.
disable-model-invocation: true
---

# Lenovo ThinkPad E14 Gen 6 — драйверы под Windows 10

## Контекст

- Модель: **ThinkPad E14 Gen 6**, тип **21M7/21M8**, MTM вида **21M700AGIG**.
- ОС: **Windows 10 x64**. На сайте Lenovo многие пакеты помечены как **Windows 11** — часто под Win10 подходят **INF от Intel** или **CAB из каталога Microsoft**, а не только Lenovo EXE.
- Проводной Ethernet по ИД: **`PCI\VEN_8086&DEV_550B`** — семейство **Intel I219**; Wi‑Fi — отдельные INF, в именах часто **`Netwtw*.inf`** (не путать с проводом).

## Где лежат готовые материалы (рабочий ПК с Cursor)

- Полный набор Lenovo: `E:\CURSOR\Lenovo_ThinkPad_E14_Gen6_21M700AGIG_W10\` (подпапки `01_…`, `03_Audio` и т.д.).
- CAB проводной сети (каталог Microsoft): `E:\CURSOR\Ethernet_Win10_Intel_I219\MUC_Intel_Net_Driver_Update_24.20.0.4_Win10.cab`.
- Wi‑Fi CAB (пример): `E:\CURSOR\E14_Win10_NetworkDrivers_staging\MUC_Intel_WiFi_net_23.60.0.10.cab`.
- Инструкции командной строки для провода: `E:\CURSOR\LAN_Wired_Ethernet_Win10\README_RU_МОИ_КОМАНДЫ.txt`.

## Критично: Wi‑Fi vs Ethernet

- После **`expand`** + **`pnputil`** если в логе только **`Netwtw08.INF` / `Netwtw6e.INF`** — установился **Wi‑Fi**, не RJ‑45.
- Для провода в распакованной папке должны быть **`e1d*.inf` / `e1r*.inf`** (или пути внутри ZIP Intel **18293** — `PRO1000\Winx64`).
- Имя CAB: проводной — **`MUC_Intel_Net_Driver_Update_...Win10.cab`** (без **`WiFi`** в имени). Файл с **`WiFi`** в имени даёт **`Netwtw*.inf`**.

## Команды (cmd от администратора)

Пользователь использует **`C:\Drivers`**. Проводной — отдельная распаковка:

```bat
rmdir /s /q C:\Drivers\LAN_unpacked
mkdir C:\Drivers\LAN_unpacked 2>nul
expand "C:\Drivers\MUC_Intel_Net_Driver_Update_24.20.0.4_Win10.cab" -F:* C:\Drivers\LAN_unpacked
dir /b C:\Drivers\LAN_unpacked\*.inf
```

Проверка: в списке **не** должно быть одних только `Netwtw*.inf` для задачи «только Ethernet». Затем:

```bat
pnputil /add-driver "C:\Drivers\LAN_unpacked\*.inf" /subdirs /install
```

Перезагрузка. Открыть cmd: **Win → cmd → правый клик → Запуск от имени администратора**.

## Если CAB Intel с CDN недоступен (403)

Использовать CAB из **Microsoft Update Catalog** или ZIP **Intel Network Adapter Driver for Windows 10** (страница Intel **18293**) с браузера на ПК с интернетом.

## Дополнительно

- Инструкция в формате Microsoft Word: [INSTALL_DRIVERS_WIN10_Lenovo_E14.docx](INSTALL_DRIVERS_WIN10_Lenovo_E14.docx) (в этой же папке со skill).
- Расширение драйвера: **`.cab`**, не `.cap`.
- Пересборка `.docx`: `Python312\python.exe build_docx.py` из каталога skill (нужен пакет `python-docx`).
