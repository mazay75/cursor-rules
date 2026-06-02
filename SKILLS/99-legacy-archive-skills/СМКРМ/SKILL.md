---
name: logicbox-plc
description: >
  Руководство по работе с ПЛК LogicBox (семейство LB241) на базе 4diac FORTE и IEC 61499.
  Используй этот skill ВСЕГДА когда пользователь упоминает: LogicBox, lbota, lbconf, lbcmd,
  lbdiscover, lbupload, прошивку ПЛК, обновление firmware, конфигурацию conf.yml,
  модули LB241, bcbase3, elprivod-cpu, или задаёт вопросы о развёртывании 4diac-проекта
  на конкретном железе. Также используй при вопросах про fboot, deploy на контроллер,
  работу с esp-idf в контексте LogicBox. Также используй при ошибках lbconf
  (Wide character, exit code, SIGPIPE, CONFSTAT) и проблемах с кодировкой conf.yml.
---

# ARCHIVE / НЕ КАНОН

Этот skill находится в архиве и используется только как справочный материал.
По умолчанию применять основные навыки из тематических папок `01-*` ... `05-*` и действующие `.cursor/rules`.
Если инструкции расходятся, приоритет у актуальных стандартов и правил проекта.

# LogicBox PLC — шпаргалка оператора

Семейство модульных ПЛК LogicBox (LB241). Программируется через IEC 61499 (4diac IDE + FORTE)
и/или IEC 61131-3 (язык ST). Управляется через CLI-утилиты из репозитория logicbox.

---

## Реальные пути (рабочая система пользователя)

| Назначение | Путь |
|---|---|
| Репозиторий управления ПЛК | `~/git/logicbox/` |
| CLI-утилиты | `~/git/logicbox/bin/` |
| Прошивки модулей (готовые .bin.xz) | `~/git/logicbox/firmware/` |
| Репозиторий сборки прошивки CPU | `~/git/elprivod-cpu/` |
| Рабочий каталог сборки | `~/git/elprivod-cpu/bcbase3/` |
| esp-idf (toolchain для ESP32) | `~/git/elprivod-cpu/esp-idf/` |
| Пользовательские функциональные блоки (FB) | `~/git/elprivod-cpu/components/forte/ext_modules/FB/` |
| Исходники FORTE | `~/git/elprivod-cpu/components/forte/org.eclipse.4diac.forte/` |
| Бинарник после сборки CMake | `~/git/elprivod-cpu/bcbase3/build/forte/` |
| Конфигурационный файл | `/home/sergdeb/git/logicbox/conf/conf.yml` |

---

## CLI-утилиты и их назначение

| Утилита | Что делает |
|---|---|
| `lbdiscover` | Обнаружение ПЛК в сети по IPv6 multicast, показывает MAC-адреса |
| `lbconf` | Загрузка конфигурации conf.yml в ПЛК |
| `lbcmd` | Чтение/запись переменных ПЛК, системные команды |
| `lbota` | OTA-обновление встроенного ПО модуля (firmware) |
| `lblog` | Чтение журнала сообщений модуля |
| `lbupload` | Компиляция и загрузка программы на ST IEC 61131-3 |

Все утилиты запускать из `~/git/logicbox/bin/` или добавить в PATH:
```bash
export PATH="$PATH:~/git/logicbox/bin"
```

---

## Прошивка модулей (firmware update / lbota)

**Терминология:** "прошивка", "firmware", "обновление ПО" — одно и то же.

### Порядок действий

```bash
cd ~/git/logicbox/bin

# 1. Узнать типы модулей в сборке
./lbcmd <ИМЯ_ПЛК>/all sys.devtype

# 2. Узнать текущие версии прошивок
./lbcmd <ИМЯ_ПЛК>/all sys.version

# 3. Прошить модуль (указать слот)
./lbota <ИМЯ_ПЛК>/<НОМЕР_СЛОТА> ../firmware/LB241DO16.bin.xz

# 4. После прошивки ВСЕХ модулей — перезагрузить
# Лучше выключить/включить питание ПЛК
# Или программно:
./lbcmd <ИМЯ_ПЛК> sys.restart=1
```

### ⚠️ Критически важные правила

- **Прошивать от самого дальнего модуля к ближнему** (к CPU)
- **Сначала прошить ВСЕ модули** — и только потом перезагружать
- Если загрузка прервалась — перезапустить с `--rewind`:
  ```bash
  ./lbota <ИМЯ_ПЛК>/<СЛОТ> --rewind ../firmware/LB241DO16.bin.xz
  ```

### Формат обращения lbota
```bash
lbota PLCNAME[/SLOT] [--rewind] /path/to/firmware.bin[.xz]
```
Если SLOT не указан — обращается к головному (master/CPU) модулю.

---

## Сборка прошивки CPU (кастомная, с FB)

Это отдельный процесс — нужен когда добавили новые функциональные блоки в 4diac.

```bash
# 1. Активировать esp-idf (при каждом новом терминале!)
cd ~/git/elprivod-cpu/bcbase3
. ../esp-idf/export.sh
# Должно написать "idf.py build" — значит всё ок

# 2. Собрать прошивку
make
# Результат: build/bcbase3.bin

# 3. Залить в CPU
cd ~/git/logicbox/bin
./lbota <ИМЯ_ПЛК> ~/git/elprivod-cpu/bcbase3/build/bcbase3.bin

# 4. Перезагрузить (лучше питанием)
```

Если esp-idf не установлен — нужно сначала:
```bash
cd ~/git/elprivod-cpu/esp-idf
./install.sh esp32,esp32s3
. ./export.sh
```

---

## Конфигурация ПЛК (conf.yml)

```bash
cd ~/git/logicbox/conf
# Создать/редактировать conf.yml

# Найти MAC-адрес нового ПЛК
cd ~/git/logicbox/bin
./lbdiscover

# Минимальный conf.yml:
# plc1:
#   slot-1:
#     macaddr: f4:12:fa:xx:xx:xx

# Загрузить конфигурацию в ПЛК
./lbconf <ИМЯ_ПЛК> --bymac   # первый раз (до получения IP)
./lbconf <ИМЯ_ПЛК>            # последующие разы

# Скачать конфигурацию из ПЛК
./lbcmd <ИМЯ_ПЛК> --getconf
```

---

## Деплой 4diac-проекта на ПЛК

```bash
# 1. В 4diac IDE — создать boot-file (fboot)
# 2. Загрузить fboot в ПЛК
./lbcmd <ИМЯ_ПЛК> --fboot <ПУТЬ>/<ИМЯ_ПРОЕКТА>_FORTE_PC.fboot

# Если нужно удалить fboot (например, деплой блокирован):
./lbcmd <ИМЯ_ПЛК> --nofboot <ПУТЬ>/<ИМЯ_ПРОЕКТА>_FORTE_PC.fboot
# Затем перезагрузить ПЛК, потом снова deploy
```

---

## Полезные системные переменные (lbcmd)

```bash
./lbcmd <ИМЯ_ПЛК> sys.version      # версия прошивки
./lbcmd <ИМЯ_ПЛК> sys.uptime       # время с последней перезагрузки
./lbcmd <ИМЯ_ПЛК>/all sys.devtype  # типы всех модулей
./lbcmd <ИМЯ_ПЛК>/all sys.version  # версии всех модулей
./lbcmd <ИМЯ_ПЛК> sys.restart=1   # перезагрузка (лучше питанием)
```

---

## Типичный полный сценарий: добавить новый ПЛК и прошить

1. Подключить ПЛК к сети
2. `lbdiscover` → скопировать MAC
3. Добавить в `conf.yml`, запустить `lbconf --bymac`
4. `lbcmd/all sys.devtype` и `sys.version` — проверить модули
5. `lbota` для каждого модуля (от дальнего к ближнему)
6. Перезагрузить питанием
7. `lbcmd sys.version` — убедиться что версии обновились

---

## ⚠️ Известные проблемы и решения (из практики)

### Ошибка `Wide character in subroutine entry at ./lbconf line 130`

**Симптомы:** lbconf падает с `Wide character` и `unexpected child exit code 29`.

**Причина:** Perl-скрипт lbconf не справляется с кодировкой файла conf.yml. Проблема НЕ в кириллице как таковой — кириллические комментарии в UTF-8 работают. Причина — в особенностях кодировки конкретного файла (редактор, BOM, невидимые символы).

**Диагностика:**
```bash
# Проверить кодировку
file /home/sergdeb/git/logicbox/conf/conf.yml

# Проверить невидимые символы
cat -A /home/sergdeb/git/logicbox/conf/conf.yml | head -20

# Проверить hex начала файла (не должно быть BOM: EF BB BF)
od -A x -t x1z -N 16 /home/sergdeb/git/logicbox/conf/conf.yml
```

**Решение — метод бисекции:**
1. Создать минимальный conf.yml (только slot-1 + macaddr), убедиться что загружается
2. Добавлять секции по одной, проверяя `lbconf` после каждой
3. Если проблема в комментариях — пересоздать файл в чистом текстовом редакторе (nano, vim)

**Быстрое решение — стрип комментариев:**
```bash
sed 's/#.*$//' conf.yml > /tmp/conf_clean.yml
./lbconf <ИМЯ_ПЛК> --bymac -f /tmp/conf_clean.yml
```

**Важно:** Файлы, созданные разными редакторами или скопированные из веб-интерфейсов,
могут содержать невидимые символы. Если lbconf отказывает — пересоздай файл в терминальном
текстовом редакторе.

### Ошибка `got SIGPIPE, probably Modbus connection failed`

**Причина:** ПЛК виден в сети (lbdiscover находит), но Modbus-соединение обрывается.

**Типичные причины:**
- ПЛК перезагружается после предыдущей загрузки конфига — подождать 5-10 секунд
- ПЛК `<noname>` (без конфигурации) — использовать `lbconf --bymac`, не lbcmd
- Проблемы со связью — проверить кабель, `lbdiscover`

### Ошибка `CONFSTAT command error: PLC not responding`

**Причина:** ПЛК не успел перезагрузиться после предыдущей загрузки конфигурации.

**Решение:** Подождать 5-10 секунд и повторить команду. При загрузке конфигурации ПЛК
может перезагружаться автоматически.

### Предупреждение `wCmd_Mode already seen elsewhere: src=forte`

**Причина:** Переменная используется и в `forte: var` (FORTE пишет), и в `modbus_server: holding`
(SCADA пишет), но в секции `var:` не указан флаг `multisource: y`.

**Решение:** Добавить `multisource: y` для всех переменных, в которые пишут из нескольких
источников (FORTE + SCADA):
```yaml
var:
  wCmd_Mode: {multisource: y, init: 0}    # Правильно
  wCmd_Mode: {init: 0}                     # НЕПРАВИЛЬНО — нет multisource
```

**Правило:** Если переменная есть и в `forte: var`, и в `modbus_server: holding` с `{var: ...}` — ей нужен `multisource: y`.

### Утилита lbconf: полезные опции

```bash
./lbconf <ИМЯ_ПЛК>                    # загрузка по IP (из conf.yml)
./lbconf <ИМЯ_ПЛК> --bymac            # загрузка по MAC через IPv6 (первый раз)
./lbconf <ИМЯ_ПЛК> --bymac -i ethN    # указать сетевой интерфейс
./lbconf <ИМЯ_ПЛК> -f /path/conf.yml  # альтернативный путь к конфигу
./lbconf --all                          # загрузить конфиг во все ПЛК
```

**Внимание:** lbconf НЕ поддерживает `-v` / `--verbose`. Для отладки — метод бисекции (минимальный конфиг → расширять порциями).

---

## ⚠️ Сборка кастомной прошивки CPU — подводные камни (из практики)

### Экспорт FB из 4diac IDE: экспортировать ТОЛЬКО свои блоки

**Проблема:** При экспорте через File → Export → 4diac Type Export, если выбрать весь проект,
IDE экспортирует ВСЕ типы включая стандартные (F_ADD, F_SUB, SUBSCRIBE, PUBLISH, FB_TON и т.д.).
Стандартные блоки содержат `#error` заглушки и ломают сборку.

**Ошибки при сборке:**
```
#error add code for INIT event!
#error add code for REQ event!
#error type contains variables of type ANY
```

**Решение:** В дереве выбора при экспорте отметить **только** папку `EXT_MODULES` (свои кастомные блоки).
Снять галки со всех стандартных библиотек (events, convert, iec61131-3, io, net, и т.д.).

**Путь экспорта:** `~/git/elprivod-cpu/components/forte/ext_modules/FB/`

**Если уже экспортировали лишнее — чистый старт:**
```bash
rm -rf ~/git/elprivod-cpu/components/forte/ext_modules/FB/*
# Заново экспортировать только EXT_MODULES из IDE
```

### Ошибка линковки `undefined reference` после экспорта

**Симптомы:** Все `.cpp` скомпилировались, но линкер выдаёт `undefined reference to 'conf_walk_modbus_server'`
или другие `undefined reference`.

**Причина:** CMake кеширует список исходников. Если файлы в компонентах менялись (добавлялись/удалялись),
кеш содержит устаревший список.

**Решение — полная пересборка:**
```bash
cd ~/git/elprivod-cpu/bcbase3
rm -rf build
make
```

**Правило:** После любых изменений в составе исходных файлов (экспорт FB, удаление файлов,
добавление компонентов) — ВСЕГДА делать `rm -rf build` перед `make`.

### Ошибка в стандартных исходниках FORTE (F_BYTE_TO_UINT)

**Симптомы:** `error: 'g_nStringIdUDINT' was not declared in this scope; did you mean 'g_nStringIdUINT'?`

**Причина:** Баг в файле `F_BYTE_TO_UINT.cpp` — неправильный тип выходной переменной.

**Решение:**
```bash
sed -i 's/g_nStringIdUDINT/g_nStringIdUINT/' \
  ~/git/elprivod-cpu/components/forte/org.eclipse.4diac.forte/src/modules/IEC61131-3/Conversion/BYTE/F_BYTE_TO_UINT.cpp
```

### Ошибка 35 errors при экспорте типов из IDE (Unknown library element type)

**Симптомы:** Диалог "4diac IDE Type Export Errors" — 35 ошибок
`Unknown library element type org.eclipse.fordiac.ide.model.libraryElement.impl.DeviceTypeImpl`

**Причина:** IDE пытается экспортировать системные типы (устройства, ресурсы, сегменты),
которые ей не принадлежат. Это баг/ограничение IDE 2.0.x.

**Решение:** Ошибки можно **игнорировать** — они касаются только системных типов.
Пользовательские FB экспортируются нормально. Проверить наличие `.cpp`/`.h` файлов в папке экспорта.

### Полный сценарий: экспорт FB → сборка → прошивка CPU

```bash
# 1. Очистить папку FB
rm -rf ~/git/elprivod-cpu/components/forte/ext_modules/FB/*

# 2. В IDE: File → Export → 4diac Type Export → выбрать ТОЛЬКО EXT_MODULES
#    Путь: ~/git/elprivod-cpu/components/forte/ext_modules/FB/

# 3. Полная пересборка (обязательно rm -rf build!)
cd ~/git/elprivod-cpu/bcbase3
. ../esp-idf/export.sh
rm -rf build
make

# 4. Прошить CPU
cd ~/git/logicbox/bin
./lbota <ИМЯ_ПЛК> ~/git/elprivod-cpu/bcbase3/build/bcbase3.bin

# 5. Перезагрузить питанием, загрузить конфиг
./lbconf <ИМЯ_ПЛК> --bymac
./lbcmd <ИМЯ_ПЛК> sys.version
```

---

## ⚠️ conf.yml: секция `forte:` — КРИТИЧЕСКИ ВАЖНО

### Переменные, используемые в FORTE, ДОЛЖНЫ быть в секции `forte: var:`

Если переменная используется в FORTE-блоках (через SUBSCRIBE/PUBLISH с `npc21[имя_переменной]`),
она **обязательно** должна быть указана в секции `forte:` → `var:`.
Без этого SUBSCRIBE/PUBLISH блоки не получат значения из Modbus holding регистров!

**Правило для multisource-переменных:**
Если переменная есть в `modbus_server: holding` (SCADA пишет) **И** используется в FORTE
(через SUBSCRIBE/PUBLISH) — она должна быть:
1. В секции `var:` с флагом `multisource: y`
2. В секции `forte: var:` в списке переменных
3. В секции `modbus_server: holding`

**Пример правильной конфигурации:**
```yaml
SMKRM:
  var:
    wCmd_Mode: {multisource: y, init: 0}    # multisource — пишут FORTE + SCADA
    wCmd_KM: {multisource: y, init: 0}
    xAuto: {}                                # только FORTE пишет
    xWork: {}

  forte:
    var:
      - wCmd_Mode          # ← БЕЗ ЭТОГО SUBSCRIBE не получит значение!
      - wCmd_KM
      - wCmd_C1
      - cmd
      - xAuto
      - xWork

  slot-1:
    modbus_server:
      tcp_port: 502
      holding50: {var: wCmd_Mode}           # SCADA пишет сюда
      holding51: {var: wCmd_KM}
```

**Типичная ошибка:** Переменная есть в `var:` и `modbus_server: holding`,
но **забыли добавить** в `forte: var:`. Результат — `lbcmd SMKRM wCmd_Mode=1` записывает
значение в holding, но SUBSCRIBE блок в FORTE его не видит.

### fboot: параметры SubApp НЕ попадают в boot-файл

**Проблема:** 4diac IDE при генерации boot-файлов не экспортирует литеральные значения,
подключённые к входам SubApp. Например, `"npc21[wCmd_Mode]"` подключенный к входу
Sub_WorkSMKRM.wCmd_Mode не попадёт в fboot.

**Следствие:** SUBSCRIBE блоки внутри SubApp не получают адрес подписки (ID).

**Решение — два варианта:**
1. **Хардкод:** Задать ID параметр прямо на блоке SUBSCRIBE внутри SubApp:
   кликнуть на SUBSCRIBE_Mode → Properties → ID = `"npc21[wCmd_Mode]"`
2. **Онлайн-деплой:** Использовать Deploy из IDE (Run → Deploy) вместо fboot —
   при онлайн-деплое параметры передаются корректно.

**Проверка:** После генерации fboot обязательно проверить:
```bash
grep 'npc21' SMKRM_FORTE_PC.fboot | grep wCmd
# Если пусто — параметры не попали, нужен хардкод
```

### SUBSCRIBE внутри SubApp: привязка событий

**Важно:** Нельзя привязывать IND от SUBSCRIBE напрямую к ReSetCmd_WORD (блок сброса команды).
Этот блок ожидает события из другого источника — со входа SubApp (REQ).
Событие должно приходить извне SubApp, а не от SUBSCRIBE.IND.

---

## lbota --bymac (наш патч)

Стандартный `lbota` не поддерживает `--bymac`. Мы добавили поддержку вручную.
Это нужно когда Modbus TCP (порт 502) не работает, но IPv6 link-local доступен.

**Патч (3 изменения в ~/git/logicbox/bin/lbota):**
1. Добавить `my $bymac;` после `my $rewind;`
2. В `parse_args` добавить обработку `--bymac`:
```perl
elsif (/^--bymac$/) {
    $bymac = 1;
}
```
3. После `my $ipaddr = ...` добавить:
```perl
if ($bymac) { $ipaddr = undef; }
```

**Использование:**
```bash
./lbota SMKRM --bymac ~/git/elprivod-cpu/bcbase3/build/bcbase3.bin
```

**Важно:** Патч нужно применять на каждой машине отдельно.
Сейчас патч есть на новом ноуте, но НЕТ на старом.

---

## Подводный камень: IP-адрес ПЛК

Если `lbcmd`/`lbota` по IP не работают (SIGPIPE), а `--bymac` работает —
проверьте что IP-адрес в conf.yml не конфликтует с другими устройствами в сети.
Пример: IP `.11` был занят → порт 502 не поднимался. Смена на `.12` решила проблему.

---

## Проектирование SubApp: ReSetCmd_WORD на IEC 61131-3

### Задача блока
Принять WORD-команду, пропустить на выход, через заданную задержку сбросить выход в 0.
Используется для автосброса команд SCADA (wCmd_Mode, wCmd_KM, cmd и т.д.).

### Версия 1 (событийная — НЕ рекомендуется)
Использует E_DELAY, E_SELECT — событийные блоки. Проблемы:
- Таймеры в Simple FB не работают
- E_DELAY — событийный блок, плохо совместим с цикличной логикой IEC 61131-3
- Конверсия WORD→BOOL теряет значение команды

### Версия 2 (IEC 61131-3 — рекомендуется)
Цепочка: **REQ → WORD2WORD_2 → WORD2WORD(0) → F_NE → FB_TON → WORD2WORD_1(0) → F_SEL → CNF**

| Блок | Роль | Параметры |
|---|---|---|
| WORD2WORD_2 | Конверсия InCmd для F_NE | IN = InCmd |
| WORD2WORD | Константа 0 (WORD) для F_NE | IN = 0 |
| F_NE | Проверка InCmd ≠ 0 | IN1=WORD2WORD_2.OUT, IN2=WORD2WORD.OUT |
| FB_TON | Таймер задержки | IN = F_NE.OUT, PT = Delay |
| WORD2WORD_1 | Константа 0 (WORD) для F_SEL | IN = 0 |
| F_SEL | Выбор: команда или 0 | G=TON.Q, IN0=InCmd, IN1=WORD2WORD_1.OUT |

**Важно про ANY-типы:** Блоки F_NE, F_SEL имеют входы типа ANY/ANY_ELEMENTARY.
FORTE не всегда корректно сопоставляет WORD с ANY напрямую.
**Всегда** используй явную конверсию через WORD2WORD (или аналог) перед ANY-входами.
Не полагайся на Parameter-значения для ANY — используй блок-конвертер.

F_MOVE не нужен — F_SEL.OUT подключается напрямую к OutCmd.

### Привязка событий в Sub_WorkSMKRM

**ВАЖНО:** Нельзя привязывать IND от SUBSCRIBE напрямую к ReSetCmd_WORD.REQ!
ReSetCmd ожидает циклические события от внешнего источника (E_CYCLE или REQ самого SubApp).
SUBSCRIBE.IND приходит однократно при изменении — этого недостаточно для работы FB_TON.

**Правильно:** REQ Sub_WorkSMKRM → ReSetCmd_WORD.REQ (циклический вызов)
**Неправильно:** SUBSCRIBE.IND → ReSetCmd_WORD.REQ (одиночное событие)

---

## Деплой проекта на ПЛК: два способа

### Способ 1: Онлайн-деплой из IDE (рекомендуется для отладки)
- IDE → Run → Deploy (или правой кнопкой на FORTE_PC → Deploy)
- Параметры SubApp передаются корректно
- Не переживает перезагрузку ПЛК

### Способ 2: Boot-файл (fboot) — для финальной загрузки
```bash
# 1. В IDE: File → Export → 4diac IDE → Boot Files
# 2. Загрузить fboot в ПЛК:
./lbcmd SMKRM --fboot /path/to/SMKRM_FORTE_PC.fboot
# 3. Перезагрузить ПЛК:
./lbcmd SMKRM sys.restart=1
# 4. Загрузить конфиг:
./lbconf SMKRM --bymac
```

**Проверка fboot:**
```bash
# FORTE стартовала и загрузила fboot?
./lblog SMKRM -100 2>&1 | grep -i "forte\|fboot\|boot"
# Должно быть: "FORTE is up and running" + "Bootfile correctly loaded"

# Переменные npc21 попали в fboot?
grep 'npc21' SMKRM_FORTE_PC.fboot | grep wCmd
```

**Если "Boot file could not be opened":**
- fboot не загружен — повторить `./lbcmd SMKRM --fboot ...`
- Перезагрузить ПЛК после загрузки

**Если FORTE молчит после загрузки fboot:**
- Стоковая прошивка CPU не содержит кастомных FB
- Нужна кастомная прошивка с экспортированными FB из EXT_MODULES

---

## Полный workflow: от проекта до работающего ПЛК

```bash
# === Сборка прошивки CPU ===
rm -rf ~/git/elprivod-cpu/components/forte/ext_modules/FB/*
# IDE: File → Export → 4diac Type Export → ТОЛЬКО EXT_MODULES
cd ~/git/elprivod-cpu/bcbase3
. ../esp-idf/export.sh
rm -rf build
make

# === Прошивка ПЛК ===
cd ~/git/logicbox/bin
./lbota SMKRM ~/git/elprivod-cpu/bcbase3/build/bcbase3.bin
./lbcmd SMKRM sys.restart=1
sleep 25
./lbconf SMKRM --bymac

# === Загрузка логики ===
# Вариант А: онлайн-деплой из IDE (Run → Deploy)
# Вариант Б: fboot
./lbcmd SMKRM --fboot /path/to/SMKRM_FORTE_PC.fboot
./lbcmd SMKRM sys.restart=1
sleep 25
./lbconf SMKRM --bymac

# === Проверка ===
./lbcmd SMKRM sys.version
./lblog SMKRM -50 2>&1 | grep forte
./lbcmd SMKRM wCmd_Mode=1
./lbcmd SMKRM wCmd_Mode xAuto xWork
```

