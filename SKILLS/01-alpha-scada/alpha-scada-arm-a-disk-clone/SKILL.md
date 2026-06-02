---
name: alpha-scada-arm-a-disk-clone
version: "1.0"
description: >-
  ARM-A Яхромская: два SSD (I944/H935), какой диск на объект, Clonezilla device-device,
  грабля ro_redos_clone, emergency, wipe sdb, keep-screen-on. Использовать при клоне диска,
  lsblk, sda/sdb, Acronis, Clonezilla, «какой диск актуален», ro_redos.
disable-model-invocation: true
---

# ARM-A: диски и клонирование (Яхромская)

## Серийники (Transcend TS512GSSD230S)

| SSD | SERIAL | Типичная роль |
|-----|--------|----------------|
| **sda** | **I944531428** | **Эталон на объект** — autostart `keep-screen-on`, актуальная SCADA |
| **sdb** | **H935161284** | Клон / запас / стенд дома (мог гаснуть монитор без DPMS-настройки) |

**Как отличить без BIOS:** после загрузки `ssh arm-lab`:

```bash
lsblk -o NAME,SIZE,MODEL,SERIAL,MOUNTPOINT
findmnt /
sudo pvs -o+pv_name
```

Корень **`/`** должен быть на **`/dev/mapper/ro_redos-root`**, PV — на **sda4** (не sdb4).

**Маркер эталона на диске:** файл  
`/home/admin/.config/autostart/keep-screen-on.desktop`  
(отключение DPMS в сессии MATE — дополнение к настройке питания мониторов).

## Грабля: `ro_redos_clone`

**Причина:** два SSD с **одинаковым LVM VG UUID** в одной машине → LVM переименовывает второй VG в **`ro_redos_clone`** → initramfs ищет **`ro_redos-root`** → **emergency**.

**Профилактика:**

1. Клон **I944 → пустой H935** (Clonezilla device-device).
2. **Первая загрузка с клона** — исходный **I944 отключён в BIOS** (или вынут).
3. Не держать **два активных клона** с одним VG без `vgimportclone` / переименования.
4. Приёмник **wipe** перед клоном — не клонировать поверх старого `ro_redos_clone`.

**Восстановление (live USB / emergency):** см. §13 в  
`guides\Инструкция_настройка_СУРСТ_Яхромская_полное_руководство_v1.7.md`  
(`vgrename ro_redos_clone ro_redos`, `dracut -f`, …).

## Документы проекта (канон)

| Документ | Путь |
|----------|------|
| Регламент | `…\Яхромская\SCADA\КЛОНИРОВАНИЕ_ДИСКА_ARM-A_регламент_v1.0.md` |
| Clonezilla чеклист | `…\Яхромская\SCADA\CLONEZILLA_ARM-A_чеклист_v1.0.md` |
| UEFI cleanup | `uefi-boot-cleanup-redos_arm-a_v1.0.md` (в SCADA или 01-Linux) |
| Очередь | `SCADA_очередь_и_на_что_обратить_внимание.md` |

## Скрипты агента

| Скрипт | Действие |
|--------|----------|
| `E:\CURSOR\tmp\probe_disks_clone_arm.sh` | Диагностика lsblk/LVM/серийники |
| `E:\CURSOR\tmp\wipe_sdb_arm.sh` | **Только H935 (sdb)** — проверка SERIAL, wipe GPT/LVM |

**STOP:** `wipe_sdb_arm.sh` требует **sda=I944** и **sdb=H935** — иначе **ABORT**.

## Состояние 28.05.2026

- **sdb очищен** под новый Clonezilla-клон.
- На объекте после выезда в **lsblk** был **только sda** — клон на второй диск **заблокирован** до установки SSD.
- **RAID Intel VROC** — отдельная тема (инструкция на Я.Диске), не путать с Clonezilla-клоном.

## Связанные скиллы

- `arm-a-npreal2-deploy-session` — SSH, Alpha-сервисы
- `alpha-scada-yakhromskaya-48h-chronicle` — хронология сессии
- `alpha-hmi-runtime-bin-rebuild` — после клона проверить Run/HMI

## История скилла

| Версия | Дата | Что |
|--------|------|-----|
| v1.0 | 2026-05-29 | I944/H935, ro_redos_clone, wipe/probe, keep-screen-on, ссылки на регламенты. |
