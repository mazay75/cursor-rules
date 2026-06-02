---
name: arm-a-npreal2-deploy-session
version: "1.3"
description: >-
  Сводный рабочий скилл-сборник для агента: SSH-доступ к ARM-A, текущее состояние
  сервера Яхромской (ядро, npreal2 v6.x, ttyMoxa устройства, udev-правила, Alpha
  сервисы), деплой SurstLDL_v10.9, диагностика Modbus RTU, чек-листы.
  Использовать при любой работе по SSH на ARM-A — от диагностики до деплоя OMX.
---

# ARM-A / npreal2: сводный скилл-сборник агента

> Создан 2026-05-12 на основе скиллов `moxa-nport-redos-alpha` (v1.12),
> `arm-lab-mate-desktop`, `alpha-hmi-runtime-bin-rebuild`, `HANDOVER_SSH_arm-lab.md`
> и живого состояния ARM-A.

---

## 1. SSH-доступ — как работать без паролей

```powershell
# Агент запускает SSH-команды прямо из PowerShell:
ssh arm-lab "hostname && uname -r"
# → ARM-A
# → 6.1.170-1.el7.3.x86_64
```

**Конфиг** `C:\Users\SERGSYSTH\.ssh\config`:
```
Host arm-lab
    HostName 192.168.1.10
    User admin
    IdentityFile C:/Users/SERGSYSTH/.ssh/id_ed25519_lab
```

**Правила для агента:**
- `ssh arm-lab "команда"` — выполнить одну команду.
- `ssh arm-lab "cmd1 ; cmd2"` — несколько команд одним вызовом.
- Длинные команды с `$переменными` лучше передавать как heredoc или через временный скрипт на сервере (PowerShell `$` внутри `"..."` интерполируется на Windows-стороне!).
- **Никогда не запрашивать у пользователя пароль** — ключ без passphrase настроен.
- На самом сервере `arm-lab` не резолвится. После входа команды выполняются напрямую.
- Если `ssh arm-lab` не работает → восстановить ключ (см. ниже).

### Восстановление ключа (если сломался)

```powershell
ssh-keygen -t ed25519 -f "$env:USERPROFILE\.ssh\id_ed25519_lab" -N ""
Get-Content "$env:USERPROFILE\.ssh\id_ed25519_lab.pub" | ssh admin@192.168.1.10 "mkdir -p ~/.ssh && chmod 700 ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"
```

---

## 2. Эталонное состояние ARM-A (Яхромская, 2026-05-12)

| Параметр | Значение |
|---|---|
| IP | 192.168.1.10 |
| ОС | РЕД ОС 7.3 MUROM |
| Ядро | `6.1.170-1.el7.3.x86_64` |
| Модуль npreal2 | загружен (`lsmod \| grep npreal2` → `360448  0`) |
| RPM npreal2 | `npreal2_6.1.170-1.el7.3.x86_64-6.0-18.el7.x86_64` |
| Инструменты npreal2 | `/usr/lib/npreal2/driver/` (mxaddsvr и др.) |
| Конфиг npreal2 | `/usr/lib/npreal2/driver/npreal2d.cf` |
| ttyMoxa устройства | `/dev/ttyMoxa00`..`/dev/ttyMoxa0f` (16 штук, hex) |
| Decimal-алиасы | `/dev/ttyMoxa0`, `ttyMoxa1`, `ttyMoxa4`, `ttyMoxa5`, `ttyMoxa8`, `ttyMoxa9`, `ttyMoxa12`, `ttyMoxa13` (через udev) |
| udev-правила | `/etc/udev/rules.d/90-scada-serial.rules` |
| /dev/scada/ | `uso1-com1..uso4-com2` (8 симлинков) ✓ |
| alpha.server | `active` |
| alpha.domain | `active` |
| RAID | Intel VROC разрушен, ОС только на `sdb` |
| Видеокарта | NVIDIA Quadro T400, драйвер 470.199.02 (DKMS) |

---

## 3. Карта NPort → ttyMoxa (v10.9, эталон)

| УСО | NPort IP | COM1 (hex) | COM2 (hex) | COM1 (decimal/alias) | COM2 (decimal/alias) |
|---|---|---|---|---|---|
| USO_1 | 192.168.1.191 | ttyMoxa**00** | ttyMoxa**01** | ttyMoxa0 | ttyMoxa1 |
| USO_2 | 192.168.1.192 | ttyMoxa**04** | ttyMoxa**05** | ttyMoxa4 | ttyMoxa5 |
| USO_3 | 192.168.1.193 | ttyMoxa**08** | ttyMoxa**09** | ttyMoxa8 | ttyMoxa9 |
| USO_4 | 192.168.1.194 | ttyMoxa**0c** | ttyMoxa**0d** | ttyMoxa12 | ttyMoxa13 |

**Правило имён:** драйвер npreal2 v6.x создаёт hex-имена (`ttyMoxa00`, `ttyMoxa04`…).
Decimal-алиасы (`ttyMoxa0`, `ttyMoxa4`…) создаются через udev как симлинки.
OMX v10.9 использует **hex-имена напрямую** — алиасы не нужны, но не мешают.

---

## 4. npreal2d.cf — текущий конфиг (рабочая копия)

```
# /usr/lib/npreal2/driver/npreal2d.cf
ttymajor=33
calloutmajor=38
#[Minor] [ServerIP] [data] [cmd] [FIFO] [SSL] [ttyName] [coutName] [interface][mode]
0   192.168.1.191  950 966 1 0 ttyMoxa00 cur00 0 0
1   192.168.1.191  951 967 1 0 ttyMoxa01 cur01 0 0
2   192.168.1.191  952 968 1 0 ttyMoxa02 cur02 0 0
3   192.168.1.191  953 969 1 0 ttyMoxa03 cur03 0 0
4   192.168.1.192  950 966 1 0 ttyMoxa04 cur04 0 0
5   192.168.1.192  951 967 1 0 ttyMoxa05 cur05 0 0
…
12  192.168.1.194  950 966 1 0 ttyMoxa0c cur0c 0 0
13  192.168.1.194  951 967 1 0 ttyMoxa0d cur0d 0 0
…
```

Резерв (FizTech): `npreal2d.cf.fis_tech_backup` лежит рядом в той же папке.

---

## 5. udev-правила (актуальные, /etc/udev/rules.d/90-scada-serial.rules)

Файл настроен под v10.9. Каждое правило создаёт:
- симлинк `/dev/scada/usoN-comM` (семантическое имя),
- симлинк `/dev/ttyMoxaXX` decimal (алиас для обратной совместимости с v10.8).

```
KERNEL=="ttyMoxa00", SYMLINK+="scada/uso1-com1 ttyMoxa0",  GROUP="dialout", MODE="0660"
KERNEL=="ttyMoxa01", SYMLINK+="scada/uso1-com2 ttyMoxa1",  GROUP="dialout", MODE="0660"
KERNEL=="ttyMoxa04", SYMLINK+="scada/uso2-com1 ttyMoxa4",  GROUP="dialout", MODE="0660"
KERNEL=="ttyMoxa05", SYMLINK+="scada/uso2-com2 ttyMoxa5",  GROUP="dialout", MODE="0660"
KERNEL=="ttyMoxa08", SYMLINK+="scada/uso3-com1 ttyMoxa8",  GROUP="dialout", MODE="0660"
KERNEL=="ttyMoxa09", SYMLINK+="scada/uso3-com2 ttyMoxa9",  GROUP="dialout", MODE="0660"
KERNEL=="ttyMoxa0c", SYMLINK+="scada/uso4-com1 ttyMoxa12", GROUP="dialout", MODE="0660"
KERNEL=="ttyMoxa0d", SYMLINK+="scada/uso4-com2 ttyMoxa13", GROUP="dialout", MODE="0660"
```

Применить после правки:
```bash
sudo udevadm control --reload && sudo udevadm trigger
ls -l /dev/scada/
```

---

## 6. Чек-лист диагностики «нет ttyMoxa»

```bash
# 1. Модуль загружен?
lsmod | grep npreal2

# 2. Устройства есть?
ls /dev/ttyMoxa* 2>/dev/null || echo "НЕТ"

# 3. Демон работает?
ps aux | grep npreal2d | grep -v grep

# 4. Конфиг не пуст?
cat /usr/lib/npreal2/driver/npreal2d.cf | grep -v '^#' | grep -v '^$'

# 5. NPort'ы пингуются?
for ip in 191 192 193 194; do ping -c 1 -W 1 192.168.1.$ip && echo "OK" || echo "FAIL"; done

# 6. Лог демона
tail -30 /usr/lib/npreal2/driver/npreal2d.log
```

### Если нет модуля

```bash
# Вручную загрузить
sudo modprobe npreal2
# Или через сервис
sudo /usr/lib/npreal2/driver/load_npreal2.sh start
```

### Если нет конфига (npreal2d.cf пуст)

```bash
# Добавить NPort'ы Яхромской (по одному!)
sudo /usr/lib/npreal2/driver/mxaddsvr 192.168.1.191 4
sudo /usr/lib/npreal2/driver/mxaddsvr 192.168.1.192 4
sudo /usr/lib/npreal2/driver/mxaddsvr 192.168.1.193 4
sudo /usr/lib/npreal2/driver/mxaddsvr 192.168.1.194 4
# Затем: переименовать в hex (отредактировать npreal2d.cf вручную ttyName колонка)
# Перезагрузить демон
sudo /usr/lib/npreal2/driver/mxloadsvr
```

---

## 7. Инструменты npreal2 (местонахождение)

Все инструменты — в `/usr/lib/npreal2/driver/`, **не в PATH**. Запускать полным путём:

| Инструмент | Что делает |
|---|---|
| `mxaddsvr <IP> <N>` | Добавить NPort (N COM-портов) в конфиг |
| `mxdelsvr <IP>` | Удалить NPort из конфига |
| `mxloadsvr` | Перезагрузить демон с новым конфигом |
| `mxstopsvr` | Остановить демон |
| `npreal2d` | Демон (запускается автоматически при старте) |
| `mxuninst` | Полная деинсталляция драйвера |

---

## 8. Деплой SurstLDL_v10.9 на ARM-A

### Предварительная проверка

```bash
# На ARM-A (через ssh arm-lab "..."):
ls /dev/ttyMoxa00 /dev/ttyMoxa04 /dev/ttyMoxa08 /dev/ttyMoxa0c
# Должны быть все 4 устройства
ping -c 1 192.168.1.191  # NPort USO_1 доступен?
ping -c 1 192.168.1.192
ping -c 1 192.168.1.193
ping -c 1 192.168.1.194
```

### Передача и установка

```powershell
# 1. Скопировать OMX на сервер (из Windows)
scp "E:\CURSOR\WORK_CURSOR\02-Alpha-SCADA\Яхромская\SCADA\DevStudio\SurstLDL_v10.9\SurstLDL\SurstLDL.omx" arm-lab:/home/admin/

# 2. Где лежит текущий проект Alpha на сервере — проверить
ssh arm-lab "ls /home/admin/Alpha.Project/ 2>/dev/null || find /opt/Automiq /home/admin -name '*.omx' 2>/dev/null | head -10"

# 3. После деплоя — перезапустить alpha.server
ssh arm-lab "sudo systemctl restart alpha.server"
ssh arm-lab "sudo systemctl status alpha.server --no-pager | head -20"
```

### После деплоя v10.9 — отключить aliases-сервис

```bash
# Сервис npreal2-aliases создавал decimal симлинки для v10.8.
# В v10.9 они ненужны (hex имена уже в OMX), но udev-правила создают их сами.
# Если сервис есть — отключить:
sudo systemctl disable npreal2-aliases.service 2>/dev/null
sudo systemctl stop npreal2-aliases.service 2>/dev/null
```

---

## 9. Проверка Modbus RTU после деплоя

```bash
# Посмотреть свежие ошибки Alpha.server
ssh arm-lab "sudo journalctl -u alpha.server -n 200 --no-pager | grep -iE 'error|warn|modbus|timeout|crc|disconnect'"

# Проверить, что Alpha видит ttyMoxa (порты открыты)
ssh arm-lab "sudo lsof | grep ttyMoxa | head -20"

# Тест порта напрямую через modpoll (если есть)
ssh arm-lab "ls ~/drv/modpoll.rar && echo 'есть'"
```

---

## 10. Alpha SCADA: ключевые сервисы

```bash
# Статус всех Alpha-сервисов
ssh arm-lab "systemctl --no-pager status alpha.server alpha.domain | head -40"

# Перезапуск (без остановки GUI)
ssh arm-lab "sudo systemctl restart alpha.server"

# Логи за последние 5 минут
ssh arm-lab "sudo journalctl -u alpha.server --since '5 min ago' --no-pager"
```

---

## 11. GUI на ARM-A (DISPLAY=:0)

```bash
# Все окна на сервере
ssh arm-lab "DISPLAY=:0 wmctrl -l"

# Перезапустить viewer Яхромской (подставить версию)
ssh arm-lab "pkill -f 'alpha.hmi.viewer.*SURST_Yachromskaya' ; sleep 2 ; DISPLAY=:0 nohup /usr/local/bin/alpha.hmi.viewer '/home/admin/Alpha.Project/HMI/SURST_Yachromskaya vX.Y/SURST_Yachromskaya.hmi' </dev/null >/tmp/viewer.log 2>&1 & disown"

# Лог viewer
ssh arm-lab "tail -30 /tmp/viewer.log"
```

---

## 12. Папки и пути (Windows-сторона)

| Что | Путь |
|---|---|
| OMX v10.9 (эталон) | `E:\CURSOR\WORK_CURSOR\02-Alpha-SCADA\Яхромская\SCADA\DevStudio\SurstLDL_v10.9\SurstLDL\SurstLDL.omx` |
| OMX v10.8 (заморожен) | `…\SurstLDL_v10.8\` — не трогать |
| Драйверы ARM-A Яхромская | `E:\CURSOR\WORK_CURSOR\02-Alpha-SCADA\Яхромская\Драйверы arm_a_yahromskaya\` |
| npreal2 RPM под 6.1.170 | На сервере: `~/drv/npreal2-rpms/npreal2_6.1.170-1.el7.3.x86_64-6.0-18.el7.x86_64.rpm` |
| NPort матрица | `E:\CURSOR\WORK_CURSOR\02-Alpha-SCADA\Moxa NPort\YAKHROMSKAYA_NPORT_MATRIX_SurstLDL_v10.8.md` (v1.4) |
| Скилл Moxa (полный) | `E:\CURSOR\SKILLS\01-alpha-scada\moxa-nport-redos-alpha\SKILL.md` (v1.7) |

---

## 13. Баг sysfs_warn_dup и патч (критично для ядра 6.1)

Официальный пакет `npreal2-6.0-18.el7` (установлен на ARM-A) содержит баг: `npreal_net_open()` вызывает `tty_register_device()` повторно для уже зарегистрированных устройств. Симптомы: 10 из 16 портов → `ENXIO`, зомби-демон.

Патч — один раз на сервере (нужен только после обновления пакета или нового ядра):

```bash
# Шаг 1: сделать бэкап
sudo cp /usr/lib/npreal2/driver/npreal2.c /usr/lib/npreal2/driver/npreal2.c.bak

# Шаг 2: найти номера строк
grep -n 'tty_register_device\|tty_unregister_device' /usr/lib/npreal2/driver/npreal2.c
# Ищем строку с tty_register_device в npreal_net_open (~3305)
# и строку с tty_unregister_device в npreal_net_close (~3343)

# Шаг 3: закомментировать (подставить реальные номера строк!)
sudo sed -i '3305s|^\(.*tty_register_device.*\)|//PATCHED_sysfs_dup_fix: \1|' /usr/lib/npreal2/driver/npreal2.c
sudo sed -i '3343s|^\(.*tty_unregister_device.*\)|//PATCHED_sysfs_dup_fix: \1|' /usr/lib/npreal2/driver/npreal2.c

# Шаг 4: создать np_ver.h (его нет после RPM-установки)
# Сделать через scp: создать локально файл и скопировать
# Содержимое np_ver.h:
#   #ifndef _NP_VER_H_
#   #define _NP_VER_H_
#   #define NPREAL_VERSION "Ver6.0"
#   #define NPREAL_BUILD "Build YYYYMMDDHHNN"
#   #endif
# Сделать директорию доступной для записи:
sudo chmod 777 /usr/lib/npreal2/driver/

# Шаг 5: скомпилировать (NP_TIMEOUT=10 обязателен!)
cd /usr/lib/npreal2/driver && sudo make module NP_TIMEOUT=10

# Шаг 6: доустановить в extra/ (Makefile кладёт в kernel/drivers/char/, нужно ещё в extra/)
sudo cp /usr/lib/npreal2/driver/npreal2.ko /lib/modules/6.1.170-1.el7.3.x86_64/extra/npreal2/npreal2.ko
sudo depmod -a

# Шаг 7: reboot
sudo reboot
```

После перезагрузки проверить:
```bash
dmesg | grep -i "sysfs_warn\|npreal"          # не должно быть sysfs_warn_dup
cat /usr/lib/npreal2/driver/npreal2d.log       # все 4 NPort должны показать "is alive"
journalctl -u npreal2.service -b0 --no-pager | tail -20
```

> **Примечание о /lib vs /usr/lib:** на РЕД ОС `/lib` — симлинк на `/usr/lib`. `/lib/modules/` = `/usr/lib/modules/`. Makefile и RPM работают через одно и то же дерево.

## 14. ФИНАЛЬНЫЙ ДИАГНОЗ И ФИК: TTY_NAME конфликт с PTY slave (2026-05-12)

### Корень всех проблем ENXIO

`#define TTY_NAME "ttyr"` — имя npreal2 TTY-драйвера в sysfs. В Linux **PTY slave-устройства** (pty_slave, major=3) используют те же имена `ttyr0`–`ttyr9` и `ttyra`–`ttyrf` в `/sys/class/tty/`. При старте демона `tty_register_device()` для minor 0–9 видит `-EEXIST` → регистрация провалена → ENXIO.

Minor 10–15 работают: decimal "ttyr10" ≠ hex "ttyra" — нет конфликта имён.

**Диагностика:**
```bash
# Проверить конфликт
cat /sys/class/tty/ttyr0/dev   # если major:minor = 3:xx → это PTY slave, не Moxa!
cat /sys/class/tty/ttyr10/dev  # если 33:10 → это Moxa (работает)
ls /sys/class/tty/ | grep ttyr | sort
```

### Фикс: изменить TTY_NAME

```bash
# ЧЕРЕЗ PYTHON (sed с кавычками через SSH не работает!)
cat > /tmp/fix_ttyname.py << 'PYEOF'
with open("/usr/lib/npreal2/driver/npreal2.c", "r") as f:
    content = f.read()
content = content.replace('#define TTY_NAME "ttyr"', '#define TTY_NAME "ttyMX"')
with open("/tmp/npreal2_patched.c", "w") as f:
    f.write(content)
print("Done. TTY_NAME lines:")
for i, line in enumerate(content.splitlines(), 1):
    if "TTY_NAME" in line and "define" in line:
        print(str(i) + ": " + line)
PYEOF
python3 /tmp/fix_ttyname.py
sudo cp /tmp/npreal2_patched.c /usr/lib/npreal2/driver/npreal2.c
```

### Ловушка initramfs: ОБЯЗАТЕЛЬНО dracut -f!

Модуль npreal2 **запекается в initramfs при установке RPM**. При каждом reboot загружается версия из initramfs, а не с диска!

**Признак проблемы:**
```bash
# Если srcversion РАЗНЫЕ — initramfs содержит старый модуль!
cat /sys/module/npreal2/srcversion        # текущий (из памяти)
modinfo /lib/modules/6.1.170-1.el7.3.x86_64/extra/npreal2/npreal2.ko | grep srcversion  # на диске
```

**Обязательный шаг после каждой пересборки:**
```bash
KVER=6.1.170-1.el7.3.x86_64
sudo cp /usr/lib/npreal2/driver/npreal2.ko /lib/modules/${KVER}/extra/npreal2/npreal2.ko
sudo depmod -a
sudo dracut -f /boot/initramfs-${KVER}.img ${KVER}   # ← БЕЗ ЭТОГО БЕСПОЛЕЗНО!
sudo reboot
# После ребута: cat /sys/module/npreal2/srcversion должен совпасть с on-disk!
```

### Проверка результата
```bash
# Все 16 портов должны открываться:
python3 /tmp/test_all.py    # все строки: SUCCESS

# alpha.server должен держать 8 портов:
sudo lsof -p $(pgrep Alpha.Server) 2>/dev/null | grep ttyMoxa

# В dmesg не должно быть warn_dup:
sudo dmesg | grep -iE "sysfs_warn|BUG:|EEXIST"   # пусто

# MXDBG подтверждает вызов драйвера:
sudo dmesg | grep MXDBG
```

## 13. Важные особенности и грабли

| Ситуация | Что делать |
|---|---|
| `mxaddsvr: команда не найдена` | Запускать полным путём: `/usr/lib/npreal2/driver/mxaddsvr` |
| Длинный блок команд — «слипается» в bash | Передавать по ОДНОЙ строке, Enter между ними |
| После `reboot` нет ttyMoxa 3-5 минут | RAID-«призрак» Intel VROC — просто ждать, не паниковать |
| `ENXIO` при открытии ttyMoxa, зомби-демон `[npreal2d]` | Баг sysfs_warn_dup в официальном пакете. Нужен патч (см. раздел 13 выше) + пересборка модуля |
| `make module` падает с `invalid type argument of unary *` | Не задан `NP_TIMEOUT`. Запускать: `sudo make module NP_TIMEOUT=10` |
| `make module` падает с `fatal error: np_ver.h: No such file or directory` | После RPM-установки нет `np_ver.h`. Создать вручную (см. раздел 13) |
| `$(uname -r)` в SSH-команде из PowerShell подставляет локальную версию | PowerShell раскрывает `$(...)` до отправки. Использовать одинарные кавычки для SSH: `ssh arm-lab 'cmd'` или писать версию явно |
| `GRUB_DEFAULT=saved` + старый `saved_entry` | После `dnf update kernel` делать `sudo grubby --set-default /boot/vmlinuz-<NEW>` |
| GUI не появляется по SSH | Добавить `DISPLAY=:0` перед командой |
| `/dev/scada/` пусто | ttyMoxa устройства ещё не созданы (npreal2d не запущен) |
| decimal vs hex: `ttyMoxa8` ≠ `ttyMoxa08` | OMX v10.9 ждёт hex; udev создаёт оба. Проверять через `ls /dev/ttyMoxa*` |
| В терминале «команда не найдена» для строк вывода | Пользователь вставил вывод агента в shell. Копировать только код-блоки |
| После пересборки модуля ENXIO не исчезает после reboot | Модуль в initramfs не обновлён! Нужно `sudo dracut -f /boot/initramfs-$(uname -r).img $(uname -r)` → reboot |
| `cat /sys/module/npreal2/srcversion` ≠ `modinfo .../extra/npreal2/npreal2.ko srcversion` | Работает СТАРЫЙ модуль из initramfs. Обязательно `dracut -f` |
| `sed` с кавычками через SSH из PowerShell → ошибка | Использовать python3 скрипт через scp или как heredoc на сервере |
| minor 0-9 ENXIO, minor 10-15 OK | Конфликт TTY_NAME="ttyr" с PTY slave. Фикс: `TTY_NAME="ttyMX"` + rebuild + dracut + reboot |
| Жив только USO_4 (`ttyMoxa0c`/`0d`), `sysfs_warn`≈10, `vermagic 6.1.170` при ядре **6.1.172** | В `extra/npreal2/` лежит **старый** `.ko` (84 KB). Полный ремонт: `make module NP_TIMEOUT=10` → копия в `extra/` → `dracut -f` → при необходимости восстановить `mxloadsvr` из `/home/admin/drv/moxa-6_02/moxa/`. **PDF на объекте:** `guides\Инструкция_датчики_Modbus_не_на_связи_ARM-A_v1.2.pdf` |
| `make clean` в driver без восстановления tools | Сервис `npreal2` → **failed** (нет `mxloadsvr`, `npreal2d`). Собрать: `make mxloadsvr npreal2d npreal2d_redund NP_TIMEOUT=10` |

**Инструкция для инженера на объекте (2026-05-26):** `E:\CURSOR\WORK_CURSOR\02-Alpha-SCADA\guides\Инструкция_датчики_Modbus_не_на_связи_ARM-A_v1.2.pdf` — сборка: `guides\build-instrukciya-modbus-arm-a.ps1`.

---

## 13a. Выгрузка IOS (`alpha.server.cfg`) без Dev Studio GUI

После правок **`SurstLDL.omx`** на ПК:

1. **`devstudio.cli build`** по **`SurstLDL.solution`** (не `.omx-project` alone).
2. Артефакты: `…/bin/локальная/Yachromskaya/ARM_A/Server/` → **`scp`** на `arm-lab:/tmp/…`.
3. Production: **`sudo cp`** → `/opt/Automiq/Alpha.Server/alpha.server.cfg` (backup с timestamp) → **`systemctl restart alpha.server`** → **active**.

**Запрещено:** бинарный патч cfg (ломает дерево сигналов). Полный регламент: **`alpha-devstudio-cli-headless`**. Проверено: **SurstLDL_v11.8**, DiagSHO с тире, 2026-05-29.

**Диски / клон:** **`alpha-scada-arm-a-disk-clone`** — I944 (объект) vs H935, `wipe_sdb_arm.sh`, Clonezilla.

**Хроника всей сессии:** **`alpha-scada-yakhromskaya-48h-chronicle`**.

---

## 14. Задачи в очереди (на момент создания скилла)

| Приоритет | Задача |
|---|---|
| 🔴 | RAID ARM-A — инструкция: `E:\YandexDisk\ОТДЕЛ ИТ\ОБЪЕКТЫ ИТ\СУРСТы\база знаний\Инструкция_восстановление_RAID_ASUS_P12R-E_v2.0.docx` |
| 🟡 | Деплой SurstLDL_v10.9 (ttyMoxa устройства готовы ✓) |
| 🟡 | Физтех: проверить `uname -r` при доступе |
| 🟢 | Schneider Electric: доступ к порталу лицензий |

---

## История версий

| Версия | Что |
|---|---|
| v1.0 | 2026-05-12. Создан на основе анализа 5 скиллов + живого состояния ARM-A. Полный сводный скилл: SSH, состояние сервера, карта NPort, npreal2d.cf, udev, деплой v10.9, диагностика, GUI, пути, грабли. |
| v1.4 | 2026-05-27. Раздел **13a**: headless IOS (`devstudio.cli` + scp cfg), ссылка на `alpha-devstudio-cli-headless`. |
| v1.3 | 2026-05-26. Ремонт на объекте (ядро 6.1.172): vermagic mismatch, симптом «только USO_4», `make clean` → восстановление из `moxa-6_02`, ссылка на PDF `Инструкция_датчики_Modbus_не_на_связи_ARM-A_v1.2`. |
| v1.2 | 2026-05-12. **ФИНАЛЬНЫЙ ДИАГНОЗ:** `TTY_NAME="ttyr"` конфликт с PTY slave → ENXIO для minor 0-9. Фикс: `TTY_NAME="ttyMX"`. Initramfs-ловушка: всегда `dracut -f` + reboot. Добавлены: диагностика srcversion (память vs диск), полная процедура TTY_NAME-патча, grабль — sed не работает с кавычками через SSH (использовать python3). Статус: все 16 портов работают, alpha.server запущен с 8 Modbus RTU портами. |
| v1.1 | 2026-05-12. Добавлен раздел 13 «Баг sysfs_warn_dup и патч»: полная процедура (бэкап → патч sed → np_ver.h → make NP_TIMEOUT=10 → depmod → reboot → проверка). Добавлены грабли: ENXIO/зомби-демон, NP_TIMEOUT, np_ver.h, PowerShell `$(uname -r)` в двойных кавычках. |
