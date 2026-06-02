---
name: alpha-hmi-runtime-bin-rebuild
description: >-
  Запуск, рестарт и пересборка скомпилированной версии HMI-проекта Alpha.HMI
  на сервере (RedOS / arm-lab). Покрывает поведение alpha.hmi.viewer и
  alpha.hmi.designer, файл output/<project>.ni.binom, чистку зависших
  designer'ов и причину «свежие правки в HMI не видны в рантайме». Использовать,
  когда что-то поправили в HMI, но runtime показывает старое; перезапускают
  viewer; чистят процессы alpha.hmi.* на сервере.
---

# Alpha.HMI: рестарт viewer и пересборка `.ni.binom`

## Главное в одну строку

В Alpha.HMI скомпилированная для рантайма версия проекта лежит в
`<project>/output/<UnitName>.ni.binom`. Этот файл **пересобирается при
старте `alpha.hmi.viewer`**, а не при сохранении в `alpha.hmi.designer`.
Если runtime показывает старую картинку — почти всегда надо рестартнуть
**viewer**, чтобы он пересобрал бинарник под текущие XML.

## Карта процессов на arm-lab

| Бинарь | Что это | Кто запускает |
|--------|---------|---------------|
| `/opt/Automiq/Alpha.HMI/alpha.hmi.designer` | редактор HMI (GUI) | пользователь |
| `/opt/Automiq/Alpha.HMI/alpha.hmi.viewer` | runtime-плеер мнемосхем | пользователь / автозапуск |
| `/usr/local/bin/alpha.hmi.designer` | bash-обёртка над designer | вызывают её |
| `/usr/local/bin/alpha.hmi.viewer` | bash-обёртка над viewer | вызывают её |
| `Alpha.HMI.Explorer` (`Explorer.hmi`) | панель тегов / диагностика | системно |
| `alpha.server.service` | основной SCADA-сервер (systemd) | systemd |
| `alpha.domain.service` | агент домена | systemd |

`alpha.hmi.viewer` и `alpha.hmi.designer` **не systemd-сервисы**, поэтому
`systemctl restart` для них **не работает** — только `pkill` + повторный
запуск.

## Полный деплой папки HMI → `Run` (Яхромская, arm-lab)

Чтобы **не держать номер версии в нескольких скриптах**, канон такой:

- **Файл с версией папки:** `E:\CURSOR\WORK_CURSOR\02-Alpha-SCADA\guides\HMI_ARM_LAB_DEPLOY_CANON.json` — поле **`hmi_folder_version`** (например `10.2`). После bump HMI — обновить JSON и пройти **`…\guides\HMI_ARM_LAB_DEPLOY_CHECKLIST.md`**.
- **Скрипт:** `E:\CURSOR\tmp\run_deploy_hmi_arm_lab_from_canon.py` — `scp` папки на сервер, удалённый **`rsync`** в `/home/admin/Alpha.Project/Run`, очистка **`output/`**, **`pkill`** viewer, **`DISPLAY=:0 nohup`** viewer. Успех в stdout: **`HMI_ARM_LAB_DEPLOY_OK`**. Если на диске в `…\SCADA\HMI\` есть папка **новее**, чем в JSON, скрипт завершится с ошибкой (напоминание обновить JSON).

Подробности bump и заморозок: **`alpha-scada-yakhromskaya-temp-hmi-v45\VERSIONING_HMI.md`**.

## Что и где смотреть

```
~/Alpha.Project/HMI/SURST_<Station> vX.Y/
├── SURST_<Station>.hmi              ← корневой файл проекта
├── objects/                         ← XML-исходники (.omobj)
└── output/                          ← скомпилированный кэш
    └── SURST_<Station>.ni.binom     ← пересобирается viewer'ом
```

Если в `output/` файл с **старой датой** (раньше последней правки в
`objects/`) — runtime крутит устаревшую сборку.

Проверка:

```bash
ssh arm-lab "ls -la '/home/admin/Alpha.Project/HMI/SURST_<Station> vX.Y/output/'"
```

## Стандартный рестарт viewer (одна строка)

```powershell
ssh arm-lab "pkill -f 'alpha.hmi.viewer.*SURST_<Station>' ; sleep 2 ; DISPLAY=:0 nohup /usr/local/bin/alpha.hmi.viewer '/home/admin/Alpha.Project/HMI/SURST_<Station> vX.Y/SURST_<Station>.hmi' </dev/null >/tmp/viewer.log 2>&1 & disown"
```

Ключевые элементы:

- `pkill -f 'alpha.hmi.viewer.*SURST_<Station>'` — убивает только viewer
  нужного проекта, **не трогает Explorer** (у него в командной строке
  другой `.hmi`-файл).
- `sleep 2` — даём процессу корректно завершиться.
- `DISPLAY=:0` — обязательно, иначе GUI не поднимется на дисплее стенда.
- `nohup ... & disown` — отвязываем от SSH-сессии.
- лог: `/tmp/viewer.log`.

Проверка после рестарта:

```powershell
ssh arm-lab "ps -ef | grep alpha.hmi.viewer | grep -v grep"
ssh arm-lab "ls -la '/home/admin/Alpha.Project/HMI/SURST_<Station> vX.Y/output/'"
```

Файл `<UnitName>.ni.binom` должен иметь свежее время модификации (момент
рестарта).

## Чистка зависших designer'ов

Designer часто остаётся открытым «со вчера» и пишет в общий кэш проекта,
конфликтуя с актуальной версией. Перед перевыкладкой полезно:

```powershell
ssh arm-lab "ps -ef | grep alpha.hmi.designer | grep -v grep"
```

Убить все designer'ы:

```powershell
ssh arm-lab "pkill -f alpha.hmi.designer"
```

Убить только конкретную версию:

```powershell
ssh arm-lab "pkill -f 'SURST_<Station> v4.7'"
```

Если не падает за 2-3 секунды — добавить `-9`:

```powershell
ssh arm-lab "pkill -9 -f alpha.hmi.designer"
```

Поднять один designer на нужной версии:

```powershell
ssh arm-lab "DISPLAY=:0 nohup /usr/local/bin/alpha.hmi.designer '/home/admin/Alpha.Project/HMI/SURST_<Station> vX.Y/SURST_<Station>.hmi' </dev/null >/tmp/designer.log 2>&1 & disown"
```

## Жёсткий «всё с нуля»

Когда хочется полностью пересобрать рантайм после крупных правок:

```powershell
ssh arm-lab "pkill -f 'alpha.hmi.designer' ; pkill -f 'alpha.hmi.viewer.*SURST_<Station>' ; sleep 2 ; DISPLAY=:0 nohup /usr/local/bin/alpha.hmi.viewer '/home/admin/Alpha.Project/HMI/SURST_<Station> vX.Y/SURST_<Station>.hmi' </dev/null >/tmp/viewer.log 2>&1 & disown"
```

`Alpha.HMI.Explorer` остаётся живым, потому что у него в командной строке
другой `.hmi` (`Explorer.hmi`), и фильтр `viewer.*SURST_<Station>` его не
ловит.

## Симптом «не вижу новые правки в рантайме»

Чек-лист от частого к редкому:

```
- [ ] У viewer'а проект тот, что нужен (ps -ef | grep viewer).
- [ ] output/<UnitName>.ni.binom свежее последней правки в objects/*.omobj.
- [ ] Нет лишних designer'ов на других версиях того же проекта.
- [ ] Версия каталога HMI совпадает с тем, что прогрузили (см. SSH-памятку).
- [ ] При рестарте viewer'а в /tmp/viewer.log нет ошибок «Cannot bind»,
      «license», «cannot create».
```

После рестарта проверить:

```powershell
ssh arm-lab "tail -30 /tmp/viewer.log"
```

## Run на Яхромской (v5.9+, проверено 28.05.2026)

Операторский рантайм — не каталог `HMI/SURST_… v5.9`, а **`~/Alpha.Project/Run`**:

```bash
SRC='/home/admin/Alpha.Project/HMI/SURST_Yachromskaya v5.9'
RUN='/home/admin/Alpha.Project/Run'
rsync -a --delete --exclude 'output/' "$SRC/" "$RUN/"
rm -f "$RUN/output/SURST_Yachromskaya.ni.binom"
# restart viewer на $RUN/SURST_Yachromskaya.hmi
```

Готовый скрипт: **`E:\CURSOR\tmp\deploy_hmi_v5.9_run.sh`**.

**Маркер v5.9 в `ButtonMenu_Diag.omobj`:** строка `TEMP: diag red blink disabled` (моргание кнопки «Диагностика» снято compile-safe; восстановление — **v5.10+**, не править v5.9 на месте).

**v5.8 — брак:** literal `false` в OM condition — не выкладывать.

## Связанные скиллы

- `alpha-hmi-letter-m` — в 90% случаев именно «не вижу правки» по букве М
  лечится этим рестартом.
- `arm-lab-mate-desktop` — если потеряли окно viewer'а на стенде
  (свернулось «никуда»).
- `alpha-scada-yakhromskaya-temp-hmi-v45` — конкретные пути для Яхромской.
- `alpha-scada-yakhromskaya-48h-chronicle` — линейка v5.4→5.9, deploy Run.

## История скилла

| Версия | Дата | Что |
|--------|------|-----|
| v1.2 | 2026-05-29 | **Деплой из JSON:** `HMI_ARM_LAB_DEPLOY_CANON.json`, `run_deploy_hmi_arm_lab_from_canon.py`, чеклист, маркер **`HMI_ARM_LAB_DEPLOY_OK`**; ссылка на **VERSIONING_HMI**. |
| v1.1 | 2026-05-29 | Run/rsync v5.9, маркер ButtonMenu_Diag, v5.8 брак. |
| v1.0 | (ранее) | viewer/designer, `.ni.binom`. |
