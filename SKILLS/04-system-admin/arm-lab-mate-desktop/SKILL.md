---
name: arm-lab-mate-desktop
description: >-
  Работа с десктоп-средой MATE на ARM-A (RedOS, arm-lab) — окна, нижняя панель,
  виртуальные рабочие места, поиск «потерявшихся» окон через wmctrl, закрытие
  и подъём GUI-приложений Alpha.HMI по SSH с DISPLAY=:0. Использовать, когда
  нужно понять состояние GUI на сервере удалённо, перезапустить окно
  alpha.hmi.viewer/designer, добавить апплет «Список окон» в панель,
  обнаружить окно на чужом рабочем столе.
---

# ARM-A (RedOS / MATE): окна и панели

## Что установлено на ARM-A

| Слой | Что | Пакет / процесс |
|------|-----|-----------------|
| ОС | RedOS 7.x (`el7.x86_64`) | — |
| DE | MATE | `mate-session`, `mate-panel`, `mate-settings-d`, ... |
| WM | Marco | `marco` |
| Display Manager | LightDM (SDDM/GDM варианты тоже встречаются) | по `loginctl` |
| Дисплей сессии админа | `:0` | `DISPLAY=:0` |

Узнать актуальную раскладку быстро:

```bash
ps -e -o comm | grep -iE 'mate-|marco|kwin|gnome-shell|fluxbox' | sort -u
```

## Топология окон Alpha.HMI

На штатно работающем стенде живут:

```
alpha.hmi.designer   (редактор HMI)        — открывается по запросу
alpha.hmi.viewer     (runtime мнемосхем)   — основной экран оператора
alpha.hmi.viewer     (Explorer.hmi)        — служебная панель тегов
```

Все три — обычные GUI-приложения, **не systemd**. По SSH перезапускаются
через `pkill -f` + `nohup ... &`. См. скилл
`alpha-hmi-runtime-bin-rebuild`.

## Удалённый просмотр окон через wmctrl

`wmctrl` показывает все окна и рабочие столы текущей X-сессии:

```bash
ssh arm-lab "DISPLAY=:0 wmctrl -l"
ssh arm-lab "DISPLAY=:0 wmctrl -d"          # список рабочих мест
```

Колонки `wmctrl -l`: id окна, номер рабочего стола (-1 = «sticky»,
0..N = соответствующий desktop), хост, заголовок. Пример рабочего стенда:

```
0x03800009  0 ARM-A /home/admin/Alpha.Project/HMI/SURST_<S> v4.X/SURST_<S>.hmi - Дизайнер Alpha.HMI
0x03200040  0 ARM-A Explorer
0x0380023b  0 ARM-A MainForm                ← это alpha.hmi.viewer
```

Найти/поднять окно по части заголовка:

```bash
ssh arm-lab "DISPLAY=:0 wmctrl -a 'MainForm'"      # активировать
ssh arm-lab "DISPLAY=:0 wmctrl -R 'MainForm'"      # перетащить и активировать
```

## Свернуть/закрыть/убить процесс окна

| Что | Команда |
|-----|---------|
| Свернуть | `DISPLAY=:0 wmctrl -r '<title>' -b add,hidden` |
| Развернуть | `DISPLAY=:0 wmctrl -r '<title>' -b remove,hidden` |
| Закрыть (вежливо, через WM) | `DISPLAY=:0 wmctrl -c '<title>'` |
| Прибить процесс | `pkill -f '<process pattern>'` |

## Виртуальные рабочие места MATE

На ARM-A 4 рабочих места. Если окно «исчезло» — частая причина: оно
ушло на другое рабочее место (например, по `Ctrl+Alt+→`). На стенде:

- `Ctrl+Alt+←` / `Ctrl+Alt+→` — между местами;
- `Alt+Tab` — между всеми окнами всех мест (зависит от настроек marco);
- В правом нижнем углу обычно есть апплет «Переключатель рабочих мест»
  (4 квадратика).

Если апплета нет — `ПКМ по панели → Добавить на панель → Переключатель
рабочих мест`.

## «Свёрнутое окно не видно в нижней панели»

Это типичный симптом ARM-А: на `mate-panel` **нет апплета «Список окон»**,
поэтому свёрнутые приложения никуда не «ложатся». Лечится одним заходом
на физический экран стенда:

```
ПКМ на нижней панели → «Добавить на панель…» →
выбрать «Список окон» (Window List) или «Переключатель окон» (Window Selector) →
«Добавить».
```

После этого все окна (включая свёрнутые и с других рабочих мест) видно
кнопками внизу.

## Запуск GUI-приложений по SSH (важно: DISPLAY=:0)

Любое GUI-приложение, запущенное по SSH, должно знать, на каком дисплее
рисовать. На ARM-A это `:0`. Шаблон:

```bash
ssh arm-lab "DISPLAY=:0 nohup <command> </dev/null >/tmp/<name>.log 2>&1 & disown"
```

Без `DISPLAY=:0` процесс стартует, но окно не появится (не к чему
привязаться) — и в `/tmp/<name>.log` будет
`Cannot connect to X server` или `QXcbConnection: Could not connect`.

## Запреты и подводные камни

- **Не запускать графику через `ssh -X`** на ARM-A без явной нужды —
  X-forwarding на RedOS работает медленно и местами рвёт UTF-8 в
  заголовках; к тому же окно появится у вас локально, а не на стенде.
- **Не использовать `findstr` с PowerShell-стороны для русских заголовков**
  окон — выводит «?». Для кириллицы в командной строке Linux —
  `grep` / `rg` с UTF-8.
- **Не плодить дублирующие GUI-процессы** — каждый пуск через
  `alpha.hmi.designer` создаёт **новый** инстанс (родитель
  `mate-session` / `bash`). Перед запуском прибейте старые.

## Пример: «потерял мнемосхему»

```powershell
# 1. Проверить, что viewer вообще жив
ssh arm-lab "ps -ef | grep alpha.hmi.viewer | grep -v grep"

# 2. Глянуть все окна и где они
ssh arm-lab "DISPLAY=:0 wmctrl -l"

# 3. Если окно есть, но на чужом desktop — притащить:
ssh arm-lab "DISPLAY=:0 wmctrl -R 'MainForm'"

# 4. Если процесса нет — рестартнуть viewer (см. alpha-hmi-runtime-bin-rebuild).
```

## Связанные скиллы

- `alpha-hmi-runtime-bin-rebuild` — рестарт GUI-приложений Alpha.HMI.
- `alpha-scada-yakhromskaya-temp-hmi-v45` — конкретные пути для Яхромской.
- `linux-redos-debian` — общий быт RedOS.
