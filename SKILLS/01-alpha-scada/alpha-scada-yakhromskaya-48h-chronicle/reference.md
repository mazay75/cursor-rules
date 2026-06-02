# Справочник: артефакты и команды (27–29.05.2026)

## Документы в проекте

| Файл | Содержание |
|------|------------|
| `Яхромская\SCADA\SCADA_очередь_и_на_что_обратить_внимание.md` | Watchlist, версии, очередь |
| `Яхромская\SCADA\КЛОНИРОВАНИЕ_ДИСКА_ARM-A_регламент_v1.0.md` | LVM `ro_redos_clone`, правила клона |
| `Яхромская\SCADA\CLONEZILLA_ARM-A_чеклист_v1.0.md` | Пошагово Clonezilla I944→H935 |
| `Яхромская\SCADA\PREFLIGHT_ARM-A_2026-05-28_v5.9.md` | Отчёт preflight |
| `Яхромская\SCADA\DevStudio\README_v11.8.md` | DiagSHO с тире |
| `guides\Инструкция_настройка_СУРСТ_Яхромская_полное_руководство_v1.7.md` | §13 диск/клон/emergency |
| `guides\Памятка_HMI_индикаторы_связи_Яхромская_v1.0.md` | Крест vs ! |
| `E:\CURSOR\tmp\deploy_ios_v118_DEVSTUDIO.md` | Деплой IOS (устарело частично → CLI-скилл) |

## HMI: линейка версий

| Версия | Суть | Статус |
|--------|------|--------|
| v5.3 | База на объекте; баг **JAOT** в туннеле | Заменена в Run |
| v5.4 | **YAAOT** в `TonnelLighting_1`, `ScreenDiag_1` | Этап исправления туннеля |
| v5.5 | DiagSHO Tahoma **14 pt** полужирный | Заморожена |
| v5.6 | DiagSHO **12 pt** (откат шрифта) | Промежуточная |
| v5.7 | База для v5.9 | Заморожена |
| v5.8 | Отключение моргания «Диагностика» — **compile error** | **Брак** |
| **v5.9** | Патч `ButtonMenu_Diag` compile-safe + Run deploy | **Продакшен** |

Патчи: `E:\CURSOR\tmp\patch_diag_blink_off_v2.py` (v5.9), `patch_diag_blink_off.py` (v5.8).

## IOS: линейка SurstLDL

| Версия | Суть | Статус |
|--------|------|--------|
| v11.4 | Журнал: «ШУ СУРСТ-N», Description щитовых | Заморозить после сдачи |
| v11.5 | DiagSho — ошибка **ШРО** | **Брак** |
| v11.6 | DiagSho = Title (с дефисом), без ШРО | Этап |
| v11.7 | Короткие подписи `Щ1.2` | Заморожена |
| **v11.8** | DiagSho = **Title с тире**; build CLI | **Продакшен cfg** |

Скрипты: `fix_diagsho_labels.py` (v11.7), `fix_diagsho_dash_v11_8.py`, `audit_diagsho.py`, `verify_diagsho_v118.py`.

## Скрипты деплоя / диагностики

| Скрипт | Назначение |
|--------|------------|
| `deploy_hmi_v5.9_run.sh` | rsync v5.9 → Run, restart viewer |
| `deploy_hmi_v5.8_run.sh` | (брак) |
| `deploy_hmi_v5.7_run.sh` | предыдущая линия |
| `preflight_arm_a_full_v59.sh` | полная проверка ARM-A |
| `probe_disks_clone_arm.sh` | lsblk, LVM, серийники |
| `wipe_sdb_arm.sh` | очистка **только** H935 (sdb) |
| `install_v118_from_tmp.sh` | cfg v11.8 → `/opt` + restart |
| `probe_alpha_cfg_strings.py` | UTF-8/UTF-16 в alpha.server.cfg |
| `patch_diagsho_cfg_utf16.py` | **Запрещено** (ломает дерево) |

## Команды SSH (шаблоны)

```powershell
ssh arm-lab "lsblk -o NAME,SIZE,MODEL,SERIAL,MOUNTPOINT"
ssh arm-lab "findmnt /; sudo vgs; sudo pvs"
ssh arm-lab "systemctl is-active alpha.server alpha.domain"
ssh arm-lab "grep 'DiagSho' /home/admin/Alpha.Project/DevStudio/SurstLDL_v11.8/SurstLDL/bin/локальная/Yachromskaya/ARM_A/Server/history.xml | head"
```

## Dev Studio CLI (Windows)

```bat
"C:\Program Files\Automiq\Alpha.DevStudio\devstudio.cli.exe" build ^
  --solution-path "E:\CURSOR\WORK_CURSOR\02-Alpha-SCADA\Яхромская\SCADA\DevStudio\SurstLDL_v11.8\SurstLDL.solution" ^
  --action rebuild
```

## Маркеры диска «на объект»

| Серийник | Роль |
|----------|------|
| **I944531428** | Эталон: `keep-screen-on.desktop`, меньше SMART hours |
| **H935161284** | Клон / запас / «домашний» без доработки DPMS |

Проверка: `ls /home/admin/.config/autostart/keep-screen-on.desktop` на смонтированном `/home` диска.
