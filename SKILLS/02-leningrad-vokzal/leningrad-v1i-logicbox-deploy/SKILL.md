---
name: leningrad-v1i-logicbox-deploy
description: >-
  ШСАУ-В1и (V1i, вытяжка V-01, Ленинградский вокзал): 4diac/FORTE, сборка bcbase3,
  LogicBox (lbconf/lbota/fboot), YAML conf.yml, SSH на ноут debian-build, комплект
  с диска СИСТЕМЫ. Use when deploying V1i firmware, configuring lbV/V1i PLC,
  copying kit to Debian laptop, or observing user on SERGDEB terminal.
version: 1.5
---

# ШСАУ-В1и — поставка на объект (4diac + LogicBox + ноут)

## Когда применять

- **V1i**, **ШСАУ-В1и**, **V-01**, историческая вытяжка тип **В** на Ленинградском вокзале.
- Сборка **кастомной прошивки** (`make` → `bcbase3.bin`), **lbota**, **lbconf**, **fboot**.
- Копирование комплекта на **ноут Debian** (`ssh debian-build`).
- Сверка **YAML ↔ программа V1i_v1.9 ↔ перечень v5.8**.

**Вместе читать:** `leningrad-exhaust-signal-canon`, `iohnik-sheet-format`, `15_4DIAC_FORTE_PLAYBOOK.md`, `logicbox-plc` (архив, детали lbota).

---

## Канон на диске Windows (`E:\CURSOR`)

Корень системы:

`E:\CURSOR\WORK_CURSOR\ОБЪЕКТЫ\Ленинградский вокзал\СИСТЕМЫ\вентиляция\историческая часть\тип В\ШСАУ-В1и\`

| Артефакт | Путь |
|----------|------|
| Программа 4diac (рабочая) | `программы\V1i_v1.9\V1i\` |
| ИОшник (заказчик) | `ИОшники\перечень сигналов ШСАУ-В1и_v5.8.xlsx` |
| YAML (имена сигналов = v5.8) | `ямлы\lbVLV_v2.1.yml` (корень **`lbVLV:`**) или `ямлы\V1i_v2.2.yml` (корень **`V1i:`**) |
| Схема PDF | `схемы, чертежи\ШСАУ-В1и.pdf` |

**Не** брать для новой логики: `lbVLV_v2.0.yml` (`wEH0`, `wEH1` — старые имена). Старые `lbV_Lv` в `V1i_v1.3…v1.6` — архив.

### Клон программы на другие шкафы **В (ист.)** (В2и…В9и)

**Нельзя** копировать `V1i_v2.0.zip` без переименования корня — в IDE будет путаница **V1i** vs **V7i**.

**Скрипт (канон):** `E:\CURSOR\IO_ASSISTANT_SKILLS\build-ioshnik-from-scheme\rebrand_4diac_project_zip.py`

Меняет только:
- каталог в zip: `V1i/` → `V7i/`;
- файл `V1i.sys` → `V7i.sys`;
- `.project` `<name>`;
- `System Name` / `Application Name` в `*.sys` + новая строка **`VersionInfo` 2.0**.

**Не меняет** имена SubApp/FB/типов.

Выход: `…\ШСАУ-В7и\программы\V7i_v2.0.zip` (импорт в 4diac → в дереве **V7i**, не V1i). YAML: корень **`V7i:`** в `V7i_v1.2.yml`.

```bash
python E:\CURSOR\IO_ASSISTANT_SKILLS\build-ioshnik-from-scheme\rebrand_4diac_project_zip.py
```

### Современная часть, тип **В (совр.)** — 35 шкафов

**Эталон логики:** тот же **`V1i_v2.0.zip`** + **`conf.yml`** (проверен на **В1и**).

**Имя программы / YAML / lbconf:** уникально по шкафу — **`V0_1`**, **`V10`**, **`V2_3`**, **`V1_V5`** (ШСАУ-В1-В5) и т.д. (не путать с историческими **V2i**…**V9i**).

**Скрипт:** `E:\CURSOR\tmp\pack_modern_v_from_v1i.py` → `{tag}_v2.0.zip`, `{tag}_v1.2.yml`, `bcbase3.bin`; перечень **max** `перечень сигналов …_v3.2.xlsx`; **rtu_addr** из **J2** перечня.

**Ноут:** `~/Рабочий стол/Ленинградский вокзал/современная часть/<В0.1|В10|…>/` — только актуальные файлы (упаковка: `pack_modern_to_debian.py`).

**fboot** — только на объекте после Deploy (как В1и).

---

## Сеть и адреса (эталон — **ИОшник**, не старый YAML)

В шапке **`перечень сигналов ШСАУ-В1и_v5.8.xlsx`** (листы ШСАУ-В1и / АСДУ):

| Параметр | Значение |
|----------|----------|
| IP ПЛК | **192.168.1.11** |
| TCP | 502 |
| RS485 | 9600, 8, N, 1 |
| Тип | В(ПЧ) |
| **Modbus RTU** | **1** |

В файлах `ямлы/lbVLV_v2.1.yml` и `V1i_v2.2.yml` в репозитории может стоять **`rtu_addr: 3`** — это **устаревший шаблон**, не перечень. В **`conf.yml` на объекте** должно быть **`rtu_addr: 1`**, как в ИОшнике.

**MAC** в `conf.yml` — с реального ПЛК (`lbconf … --bymac`), не копировать `fc:01:2c:…` из шаблона вслепую.

---

## Имя ПЛК в LogicBox ↔ корень в conf.yml

**Корневой ключ** в `conf.yml` **должен совпадать** с именем в `./lbconf` / `./lbota` / `./lbcmd`:

| Источник YAML | Корень в conf.yml | Команда |
|---------------|-------------------|---------|
| `V1i_v2.2.yml` | **`V1i:`** | `./lbconf V1i`, `./lbota V1i …` |
| `lbVLV_v2.1.yml` | **`lbVLV:`** | `./lbconf lbVLV` (или как заведено в discover) |

В истории встречалось **`lbV`** — это **другое** имя; если в `conf.yml` только **`V1i:`**, команды с **`lbV`** дадут ошибку (`lbV' not present`). **Не путать** с другими объектами (`SMKRM`, `P3V5`).

Файл для загрузки в репозиторий LogicBox: **`~/git/logicbox/conf/conf.yml`** (расширение **`.yml`**, не `.yaml`).

---

## Порядок работ на объекте (зафиксировано с пользователем)

```text
1. 4diac IDE: импорт V1i_v1.9, Deploy/DE → ext_modules/FB
2. esp-idf: . ../esp-idf/export.sh
3. bcbase3: make → bcbase3.bin
4. Положить актуальный YAML в **`~/git/logicbox/conf/conf.yml`** (копия из `ямлы/conf_*_vX.Y.yml` с диска СИСТЕМЫ), затем **`./lbconf <ИМЯ>`** — **без `-f`**
5. lbota <ИМЯ> …/bcbase3.bin
6. Проверка работы на объекте
7. fboot — ТОЛЬКО В КОНЦЕ («зацементировать» после отключения питания)
```

**До проверки fboot не делать.** Если Deploy после fboot не идёт — `--nofboot`, перезагрузка, снова Deploy (шпаргалка v1_3).

---

## SSH с ПК Cursor → ноут (как `arm-lab`)

**Памятка:** `E:\CURSOR\WORK_CURSOR\01-Linux-RedOS-Debian\HANDOVER_SSH_debian-build.md`

```powershell
ssh debian-build
```

| | |
|--|--|
| Wi‑Fi (SSH) | `192.168.1.8`, пользователь `sergdeb` |
| Ethernet (контроллер) | `192.168.1.220` — не для SSH с Windows |
| **Не путать** | `~/Desktop/` ≠ **`~/Рабочий стол/`** (на экране — русская локаль) |

**STOP — не спрашивать у пользователя, как подключиться**: алиас `debian-build` уже в `~/.ssh/config` на Windows-машине, подключение всегда `ssh debian-build` без дополнительных параметров. Агент должен сразу использовать SSH — не уточнять реквизиты.

Наблюдение сессии: `ssh debian-build "tail -20 ~/.bash_history"`, проверка `bcbase3.bin`, `ext_modules/FB`, `~/git/logicbox/conf/conf.yml`.

### Деплой YAML на контроллер через ноут (без флешки)

Когда нужно обновить `conf.yml` для конкретного шкафа (например `В9и`, `V9i`):

```powershell
# 1. Скопировать YAML на ноут как conf.yml
scp "E:\CURSOR\WORK_CURSOR\ОБЪЕКТЫ\Ленинградский вокзал\СИСТЕМЫ\вентиляция\историческая часть\тип В\ШСАУ-В9и\ямлы\V9i_v1.8.yml" debian-build:"/home/sergdeb/git/logicbox/conf/conf.yml"

# 2. Архивная копия на рабочий стол ноута
ssh debian-build "mkdir -p '/home/sergdeb/Рабочий стол/Ленинградский вокзал/В9и/ямлы' && cp /home/sergdeb/git/logicbox/conf/conf.yml '/home/sergdeb/Рабочий стол/Ленинградский вокзал/В9и/ямлы/V9i_v1.8.yml'"
```

После этого на ноуте: `cd ~/git/logicbox/bin && ./lbconf V9i`

---

## Комплект на рабочем столе ноута

**Путь:** `~/Рабочий стол/Ленинградский вокзал/<имя шкафа>/` (для В1и: **`В1и`** — кириллица **В** + **1** + **и**).

**Копировать зеркало** каталога **`СИСТЕМЫ\…\ШСАУ-В1и\`** — **пять папок как на диске**:

`ИОшники/`, `панельки/`, `программы/`, **`схемы, чертежи/`**, `ямлы/`

**Не** делить `схемы, чертежи` на две папки; **не** выдумывать `документация/` вместо структуры СИСТЕМЫ.

```powershell
python E:\CURSOR\tmp\pack_v1i_to_debian.py
scp -r E:\CURSOR\tmp\debian_kit_ШСАУ-В1и\. debian-build:"/home/sergdeb/Рабочий стол/Ленинградский вокзал/В1и/"
```

---

## Команды на ноуте (шпаргалка)

```bash
# 4diac → FB уже в ext_modules после Deploy

cd ~/git/elprivod-cpu/esp-idf && . ./export.sh
cd ~/git/elprivod-cpu/bcbase3 && make

cd ~/git/logicbox/bin
./lbconf V1i              # читает ../conf/conf.yml по умолчанию
# ./lbconf V1i --bymac    # только если нужен link-local по MAC (ipaddr в YAML игнорируется)
# ./lbconf V1i --bymac -i enp2s0f0   # если несколько NIC — интерфейс из lbdiscover
./lbota V1i ~/git/elprivod-cpu/bcbase3/build/bcbase3.bin

# после проверки:
./lbcmd V1i --fboot /home/sergdeb/V1i_FORTE_PC.fboot
```

Шпаргалка Excel: `E:\YandexDisk\ОТДЕЛ ИТ\База знаний\по 4Diac и Linux\инструкции, шпаргалки\Шпаргалка_по_созданию_прошивки_для_ПЛК_v1_3.xlsx`

Установка toolchain: `E:\CURSOR\Клод\02_ARCHIVE\install-elprivod-cpu.md`

---

## Сверка YAML / программа / ИОшник

| Проверка | Критерий |
|----------|----------|
| Имена Forte | `cmd`, `wEH01`, `wEH11`, `wEM01`, `xStatusDamp_Fan1`, `xAlarmFC_Fan1`, `xStartStop`, … = **V1i_v1.9** и **v5.8** |
| Modbus holding | `holding16`→`cmd`, `holding30–32`→моточасы = **%MW16**, **%MW30–32** в перечне |
| **rtu_addr** | **1** из перечня, не **3** из старого YAML |
| **ipaddr** | **192.168.1.11** из перечня |

---

## STOP-лист агента

- **`lbconf` на ноуте:** только **`./lbconf V1i`** или **`./lbconf V1i --bymac`** (при необходимости **`-i ethN`**). **Не советовать** **`-f`**, **`-f ../conf/conf.yml`** и любые полные пути — оператор кладёт YAML в **`~/git/logicbox/conf/conf.yml`**, утилита сама берёт этот файл.
- **Не** писать **`./lbconf conf.yml`** — имя аргумента = **корень в YAML** (`V1i`), не имя файла.
- **Не** ссылаться на `rtu_addr: 3` в `ямлы/` как на эталон В1и — эталон **перечень v5.8 → 1**.
- **Не** копировать комплект в `~/Desktop/` — только **`~/Рабочий стол/`**.
- **Не** предлагать **fboot** до проверки программы на объекте.
- **Не** путать **V1i** / **lbV** / **SMKRM** / **lbVLV** в `lbconf`.
- Bump **ИОшник/YAML/4diac** на Windows — по `00_VERSION_BUMP_MANDATORY.md` (отдельно от сессии на ноуте).

---

## Связь

| Файл | Назначение |
|------|------------|
| `HANDOVER_SSH_debian-build.md` | SSH, пути ноута |
| `leningrad-exhaust-signal-canon` | имена/наименования всех вытяжек |
| `iohnik-sheet-format` | оформление перечня |
| `E:\CURSOR\tmp\debian-build_session_V1i_observation.md` | журнал сессии (опционально) |

## Тип В(ПЧ) историческая часть — общие правила (В1и, В2и, …)

Все шкафы **В(ПЧ)** исторической части имеют одинаковую 3-модульную структуру (A2 DI + A3 DI + A4 DO).  
**Принципиальное различие В1и vs В2и:**

| | ШСАУ-В1и | ШСАУ-В2и |
| --- | --- | --- |
| A3/DI0 | `xAlarmFC_Fan1` | `xAlarmFC_Fan1` |
| A3/DI1 | `xReserve_A3_DI01` (+24В резерв) | `xReserve_A3_DI01` (+24В резерв) |
| A3/DI2 | `xAlarmStop` | `xAlarmStop` |
| A2/DI11 | `xStatusQF_Damps` | `xStatusPowerDamps` |
| A2/DI12 | `xStatusDamp_Fan1` | `xStatusDamp1` |
| rtu_addr | 1 | 2 |

**Правило: перед правкой канала xAlarmStop — ВСЕГДА читать схему PDF** из папки шкафа (`схемы, чертежи/` или `ШСАУ-Xи_сверка_схема_PDF_vX.Y.md`). Не угадывать по аналогии без схемы.

**Программа V2i_v2.3.zip** — эталон для В2и:
- Sub_SlotDI_A3: ID0=FC, ID1=Reserve, ID2=AlarmStop; оба экземпляра FB_NOT на IN2
- Sub_SlotDI_A2: ID11=xStatusPowerDamps, ID12=xStatusDamp1
- Связь Sub_SlotDI_A3.IN0 → Sub_Fan.xAlarmFCsens (привязка FC)

## История

| Версия | Дата | Что |
|--------|------|-----|
| 1.5 | 2026-06-01 | **STOP-правило SSH:** не спрашивать реквизиты, `debian-build` уже в ssh/config. Добавлен раздел «Деплой YAML через ноут без флешки» (scp → conf.yml → ./lbconf). |
| 1.4 | 2026-05-31 | Добавлен раздел **В(ПЧ) историческая часть**: таблица В1и vs В2и, правило схемы, эталон программы V2i_v2.3. |
| 1.3 | 2026-05-31 | **lbconf:** только `./lbconf V1i` / `--bymac`; запрет советовать `-f` и пути; YAML → `conf/conf.yml` до команды. |
| 1.2 | 2026-05-27 | Современная часть: 35 шкафов V0_1…V16, pack_modern_v_from_v1i.py, ноут `современная часть/`. |
| 1.1 | 2026-05-27 | **rebrand_4diac_project_zip.py** — клон V1i→V2i…V9i с именем System/Application = V7i и т.д. |
| 1.0 | 2026-05-27 | Создано: SSH debian-build, зеркало СИСТЕМЫ на стол, порядок 4diac→make→lbconf→lbota→fboot, rtu_addr=1 из ИОшника, корень V1i/lbVLV в conf.yml. |
