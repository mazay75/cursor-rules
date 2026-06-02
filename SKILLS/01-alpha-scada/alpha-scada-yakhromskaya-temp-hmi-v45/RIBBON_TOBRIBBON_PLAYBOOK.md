# TobRibbon — активная вкладка (Яхромская HMI)

**Проект:** `E:\CURSOR\WORK_CURSOR\02-Alpha-SCADA\Яхромская\SCADA\HMI\`  
**Журнал версий B/A:** `…\HMI\RIBBON_NAV_VARIANTS.md` (обновлять при каждом bump ленты).  
**Скрипты (канон):** `E:\CURSOR\tmp\patch_tobribbon_v83_gradient.py`, `E:\CURSOR\tmp\bump_hmi_v82_ribbon_uuid.py`.

---

## Что работает на рантайме (проверено)

| Вариант | Папка | Механизм |
|--------|-------|----------|
| **A (эталон UI)** | **v6.5** | `RibbonBorder` на **каждой** кнопке, `do-trace Visible`: `notifying_uint4_1 == N` |
| **B3 (градиент)** | **v8.3** (проба arm-lab) | `LinearGradient_1` **в экземпляре** каждой `RbnBtn_N`, `do-trace Color` на точках; `SetRibbonActive` → только `notifying_uint4_1=idx` |

**Продакшен ARM-A Run** по-прежнему **v5.9** (лента без градиента B3). Эксперименты — только `ssh arm-lab`, не трогать боевой Run без явной просьбы.

---

## STOP-лист агента (запрещено)

1. Имена экземпляров на ленте **`Button_1`…`Button_7`** — коллизия с **типом** `Button_1`; скрипт `Button_1.LinearGradient_1…` красит **только «Тоннель»**. Использовать **`RbnBtn_1`…`RbnBtn_7`**.
2. Перекраска градиента **только скриптом** `RbnBtn_N.LinearGradient_1.GradientPoint_X.Color=…` **без** вложенного `LinearGradient_1` в `TobRibbon.omobj` на каждой кнопке — на рантайме снова синий только у первой вкладки.
3. **`notifying_uint4_1[0]=idx`** и сравнения **`notifying_uint4_1[0] == N`** в ленте — канон **скаляр**: `notifying_uint4_1=idx`, в `do-trace`: `notifying_uint4_1 == N` (как **v6.5**).
4. Копия `.omobj` в новый тип (**`ButtonMenuRibbon`**) с **теми же `uuid=`**, что в `ButtonMenu.omobj` — **«Не удалось скомпилировать дизайн юнит»**. У всех узлов нового типа — **новые** UUID (формат **8-4-4-4-12**).
5. Искусственные UUID с **11 hex** в последней группе (кейс v8.0) — критическая ошибка viewer.
6. `do-trace Color` **только в типе** `ButtonMenu` / `ButtonMenuRibbon` без **экземпляра** на `TobRibbon` — на фоне остаётся серый типа; для B3 градиент на ленте — **cardinal 2** внутри каждого `RbnBtn_*`.
7. **`LinearGradient_1` в типе `ButtonMenu_Diag`** со **статическими** точками (без `do-trace` на ленте) — на рантайме **перекрывает** экземплярный градиент с `do-trace` на `TobRibbon`: активная «Обзор» **не** «голубеет». Канон как у **`ButtonMenuRibbon`**: в **`ButtonMenu_Diag.omobj` узла `LinearGradient_1` на уровне типа нет** (**v10.6+**). См. раздел **`RbnBtn_7`** ниже.
8. Оверлеи `RibbonGradActive`, скрытие `LinearGradient_1` + `ValueChanged` — см. брак v7.2–v7.7 в `RIBBON_NAV_VARIANTS.md`.
9. Бирюзовая обводка **`Rectangle_1`** по периметру кнопки (v6.0–v6.1) — не переключается на 2–7.
10. **Деплой `TobRibbon.omobj` на arm-lab в папку `SURST_Yachromskaya v9.9` из файла репозитория `…\SURST_Yachromskaya v9.8\objects\TobRibbon.omobj` без сверки** — риск затереть рабочий v9.9: в **v9.8** в истории снова могут оказаться **яркие** активные цвета `0xff2878c0` / `0xffb8ddf5` на вкладках **1–6**, тогда как на **v9.9** согласована **мягкая** палитра (см. ниже). Канон снимка для быстрого деплоя: **`E:\CURSOR\tmp\TobRibbon_v99_current.omobj`** (при ручных правках на сервере — обновить `scp arm-lab:…/objects/TobRibbon.omobj` в этот файл).

---

## Канон B3 (градиент v8.3+)

### Две палитры «активной» вкладки (не путать)

| Контекст | Точки 1 и 3 (активно) | Точка 2 (активно) | Примечание |
|----------|------------------------|-------------------|------------|
| **B3 «классика»** (док v8.3 / старые сборки) | `0xff2878c0` | `0xffb8ddf5` | Ярче, как шестерёнка «Настройки» |
| **Мягкая лента arm-lab `v9.9`** (согласовано с заказчиком) | `0xff6f7f8f` | `0xffc5d0dc` | Менее выделяется на фоне серого |

**Неактивная** в обоих случаях: `0xff7c7c7c` / `0xffd5d5d5` / `0xff7c7c7c`.

Как у шестерёнки «Настройки», **не** бирюза `#01e3e6` / `#00acac` — для **заливки клика** на ленте.

### `SetRibbonActive(idx)` — тело

```text
notifying_uint4_1=idx;
```

Без присвоений `GradientPoint`, без `[0]`.

### На каждой `RbnBtn_N` в `TobRibbon.omobj`

- Базовый тип ленты: **`ButtonMenuRibbon`** (`RbnBtn_7` — **`ButtonMenu_Diag`**, отдельный тип).
- Перед `Handler_RibbonClick` — блок **`LinearGradient_1`**, `cardinal="2"`, `Rotation=10`, `ZValue=1`.
- На **`GradientPoint_1/2/3`** — `do-trace target="Color"`:

```text
// «Классика» B3:
notifying_uint4_1 == N ? 0xff2878c0 : 0xff7c7c7c   // GP1, GP3
notifying_uint4_1 == N ? 0xffb8ddf5 : 0xffd5d5d5   // GP2
// Мягкая палитра v9.9 arm-lab:
notifying_uint4_1 == N ? 0xff6f7f8f : 0xff7c7c7c
notifying_uint4_1 == N ? 0xffc5d0dc : 0xffd5d5d5
```

(`N` = 1…7 для соответствующей кнопки.)

### `RbnBtn_7` («Обзор»), тип **`ButtonMenu_Diag`**

**Канон v10.6+ (как у `ButtonMenuRibbon`):** в **`ButtonMenu_Diag.omobj` на уровне типа не должно быть узла `LinearGradient_1`.** Статический градиент в типе (серые точки без `do-trace` на ленте) на рантайме **перекрывает** экземплярный **`LinearGradient_1`** с **`do-trace`** внутри **`RbnBtn_7`** на **`TobRibbon.omobj`** — активная «Обзор» **не получает** мягкий голубой B3. В типе остаются **`Rectangle_1`** (обводка/оверлей по логике), **`error_diag_bool`** и прочая diag-логика — **без** фонового градиента на типе.

На **экземпляре** `RbnBtn_7` в `TobRibbon.omobj`: тот же блок **`LinearGradient_1`**, `cardinal="2"`, **`Rotation=10`**, **`ZValue=1`**, **`do-trace`** на точках с **`== 7`**, и нейтральные **`Brush`/`Pen`/`OnClick*`** как у **`ButtonMenuRibbon`** (**`OnClickBrushColor`** `0xfff0f0f0`, **`OnClickPenColor`** `0xff000000`, и т.д.). В **типе** `ButtonMenu_Diag` **`OnClickBrushColor` / `OnClickPenColor`** выровнены под **`ButtonMenuRibbon`**, чтобы бирюза по умолчанию не вспыхивала при клике.

**История антипаттернов:**
- **`Visible=false`** на типовом **`LinearGradient_1`** (**v10.1**) — градиент «Обзор» **пропадает** полностью. Откат **`Visible=true`** (**v10.2**), но при **наличии** статического типового градиента активный B3 на «Обзор» всё равно мог **не совпадать** с соседними вкладками — **v10.6**: типовой **`LinearGradient_1`** **удалён** целиком.

### Тип `ButtonMenuRibbon.omobj` и зеркало в **`ButtonMenu_Diag`**

- **`ButtonMenuRibbon`:** **без** `LinearGradient_1` в типе (градиент только на экземплярах ленты), **без** `do-trace` на градиенте в типе (в отличие от `ButtonMenu` с аварийным `do-trace`).
- **`ButtonMenu_Diag` (v10.6+):** то же — **без** `LinearGradient_1` в типе; градиент B3 только в экземпляре **`RbnBtn_7`** на **`TobRibbon.omobj`**.
- Строка в **`SURST_Yachromskaya.hmi`**: `<object file="ButtonMenuRibbon.omobj" filter="Buttons/Ribbon"/>` (и отдельно **`ButtonMenu_Diag.omobj`**).

### Обработчики (без изменений с v6.2)

- `ButtonPressed` / `MouseClick` → `SetRibbonActive(N)` + `Handler_Open` (`open-in-frame`).
- `Initializer_2` / `Initialized` → `SetRibbonActive(1)`.

---

## Канон A (полоска v6.5)

- Дочерний **`RibbonBorder`** (Rectangle 124×4, Y=32, `#008B8B`, Z=100) **внутри каждой** кнопки.
- `do-trace Visible`: `notifying_uint4_1 == N`.
- `SetRibbonActive`: `notifying_uint4_1=idx;` только.

Папка **заморожена** — не перезаписывать.

---

## Bump и деплой

### Согласованный цикл (arm-lab — первично)

Для итераций по ленте и «Обзор» договорённость с заказчиком: **первично сервер** — правка → выкладка в **`Run`** → перезапуск **`alpha.hmi.viewer`** → вы смотрите картинку на стенде → правка → снова деплой. **Репозиторий на ПК** (`WORK_CURSOR\…`) — **отдельный шаг** фиксации после согласования («потом всё поместим»), а не то, от чего зависит «увидел ли пользователь результат». Агенту: **не подменять** этот порядок советами вида «откройте проект из репо», если пользователь работает **только** через viewer на arm-lab; в ответе держать фокус на **деплое в `Run` и логе успеха**.

### Почему на экране может быть «старое»

Каталог **`~/Alpha.Project/Run`** на сервере **не** обновляется сам, даже если файлы уже изменены где-то ещё. Пока не выполнен **явный** деплой (например `python E:\CURSOR\tmp\run_deploy_hmi_arm_lab_from_canon.py` с актуальным **`guides\HMI_ARM_LAB_DEPLOY_CANON.json`**) и не подтверждён успех (**`HMI_ARM_LAB_DEPLOY_OK`** в выводе / логе), viewer показывает **предыдущую** сборку.

1. **Glob** `SURST_Yachromskaya v*` → max **(X,Y)**, Y одна цифра; после **v8.9** → **v9.0**, не `v8.10`.
2. Новая папка, правки только там; **`FileExistsError`** при коллизии имени.
3. **arm-lab:** `scp` папку → `E:\CURSOR\tmp\deploy_hmi_vM.N_run.sh` (LF, проверка лога: нет «Не удалось скомпилировать», нет «Некорректный UUID»).
4. В ответе агента — **«Версии в этом ответе»**.

### Только лента: `SURST_Yachromskaya v9.9` → `Run` (arm-lab)

- Скрипт: **`E:\CURSOR\tmp\run_deploy_gradient_v99.py`** — кладёт **`TobRibbon.omobj`** в `…/HMI/SURST_Yachromskaya v9.9/objects/`, затем **`rsync`** каталога **`v9.9` → `~/Alpha.Project/Run`**, перезапуск **`alpha.hmi.viewer`**, grep **`/tmp/viewer.log`** (успех: строка **`GRADIENT_V99_DEPLOY_OK`**).
- **Источник для `scp` (зафиксировано в скрипте):** **`E:\CURSOR\tmp\TobRibbon_v99_current.omobj`** — не подменять бездумно копией из **`…\SURST_Yachromskaya v9.8\`**.
- После **ручных** правок `TobRibbon` **на сервере** — обновить локальный снимок:  
  `scp "arm-lab:/home/admin/Alpha.Project/HMI/SURST_Yachromskaya v9.9/objects/TobRibbon.omobj" "E:\CURSOR\tmp\TobRibbon_v99_current.omobj"`.

### Полная папка HMI `SURST_Yachromskaya v10.x` → arm-lab + `Run`

- **Номер папки в одном месте:** **`E:\CURSOR\WORK_CURSOR\02-Alpha-SCADA\guides\HMI_ARM_LAB_DEPLOY_CANON.json`** (`hmi_folder_version`; при bump — поднять и пройти **`HMI_ARM_LAB_DEPLOY_CHECKLIST.md`**). Сейчас в каноне обычно **`10.8`** (полный деплой); лента «Обзор» / **`ButtonMenu_Diag`** без типового **`LinearGradient_1`** — из **`v10.6`** (градиент только в экземпляре на **`TobRibbon`**). Подписи **`ScreenDiag`** (**`DiagSurst_2`**, **`DiagSurst_SHA`**) — как в **v10.6** (данные из IOS), не хардкодить в HMI.
- Скрипт: **`E:\CURSOR\tmp\run_deploy_hmi_arm_lab_from_canon.py`** — **`scp -r`** локальной папки **`…\HMI\SURST_Yachromskaya v*`** (версия из JSON), затем **`rsync`** в **`Run`**, перезапуск **`alpha.hmi.viewer`** (успех: **`HMI_ARM_LAB_DEPLOY_OK`**). Старое имя **`run_deploy_hmi_v102_to_arm_lab.py`** — редирект на тот же скрипт.
- **`run_deploy_hmi_v101_to_arm_lab.py`** / **`v10`** — **редиректы** на тот же канон.
- **`v10.0`…`v10.5`** — заморожены по линии работ; **`v10.2`** остаётся эталоном попытки «только `Visible=true`» на типе Diag; **актуальная линия «Обзор» = B3 как у соседей** — **`v10.6+`**.

---

## Диагностика «синий только Тоннель»

| Симптом | Вероятная причина |
|--------|-------------------|
| Синий только вкладка 1 | Скрипт по `Button_1` / `RbnBtn_1` без instance-градиента; или `notifying_uint4_1[0]` |
| Все серые, не компилируется | Дубли UUID между `.omobj` |
| v7.5 «не переключалось» | `Button_1` тип + `do-trace` аварий в `ButtonMenu` на типовом градиенте; без `ButtonMenuRibbon` |
| «Обзор» без голубого B3 при активной вкладке (серый как неактивная) | В типе **`ButtonMenu_Diag`** остался **`LinearGradient_1`** со статическими точками — перекрывает экземплярный `do-trace` на **`TobRibbon`**. Канон: **удалить** типовой градиент (**v10.6**). |
| «Обзор» белая, без серого/градиента | **`Visible=false`** на типовом **`LinearGradient_1`** в **`ButtonMenu_Diag`** — откат (**v10.2**); экземпляр **`ZValue=1`** как у **`v9.9`** |

**Откат UI:** деплой **v6.5** (`deploy_hmi_v6.5_run.sh`).

---

## История playbook

| Версия | Дата | Что |
|--------|------|-----|
| v1.11 | 2026-05-29 | **Деплой v10.8:** канон **`10.8`**; подписи **`ScreenDiag`** снова как **v10.6** (IOS / `SubString`); **v10.7** с хардкодом подписей — не канон. |
| v1.10 | 2026-05-29 | **Процесс:** согласованный цикл **arm-lab первичен** (деплой `Run` → viewer → фидбек); репозиторий — фиксация после; убран акцент «откройте из репо» как условие увидеть результат. Техническое: `Run` не обновляется без деплоя. |
| v1.9 | 2026-05-29 | **«Обзор» / Diag:** канон **v10.6+** — в типе **`ButtonMenu_Diag` нет `LinearGradient_1`** (как у **`ButtonMenuRibbon`**); статический градиент типа перекрывал экземплярный B3. STOP №7; деплой через **`HMI_ARM_LAB_DEPLOY_CANON.json`** (**`10.6`**). Уточнены антипаттерны **`Visible=false`** (v10.1) vs удаление типового градиента. |
| v1.8 | 2026-05-29 | Полный деплой: **`HMI_ARM_LAB_DEPLOY_CANON.json`** + **`run_deploy_hmi_arm_lab_from_canon.py`**, маркер **`HMI_ARM_LAB_DEPLOY_OK`**; старый **`run_deploy_hmi_v102…`** — редирект. |
| v1.7 | 2026-05-29 | **v10.2:** откат **`Visible=false`** на типе **`ButtonMenu_Diag`** (ломал градиент «Обзор»); **`ZValue=1`** на экземпляре; деплой **`run_deploy_hmi_v102_to_arm_lab.py`**; **`v10.1`** заморожена; **v101**-скрипт → редирект на **v102**. |
| v1.6 | 2026-05-29 | Уточнения **v10.x**: рабочая папка **`v10.1`**, **`v10.0` заморожена**; **`ButtonMenu_Diag`** — не «только v10.0»; синхронизация с **`RIBBON_NAV_VARIANTS`**, **`PASTE_IN_NEXT_CHAT_…`**, **`yakhromskaya-hmi-version-single-digit.mdc`**. |
| v1.5 | 2026-05-29 | **Bump:** полный деплой **`v10.1`** (`run_deploy_hmi_v101_to_arm_lab.py`, **`HMI_V101_DEPLOY_OK`**); **`v10.0`** заморожена; старый скрипт v10 → редирект. |
| v1.4 | 2026-05-29 | ~~**Обзор / Diag:** типовой **`LinearGradient_1`** → **`Visible=false`**~~ — **ошибка** (рантайм гасит градиент «Обзор»); см. **v1.7**. |
| v1.3 | 2026-05-29 | Деплой полной **`v10.0`** на arm-lab: **`run_deploy_hmi_v10_to_arm_lab.py`** → **`HMI_V10_DEPLOY_OK`**. |
| v1.2 | 2026-05-29 | **`v10.0`:** «Обзор» — полный neutral Brush/Pen как Ribbon + **`ZValue=50`** у градиента; ось **v9.9→v10.0** в **VERSIONING_HMI**. |
| v1.1 | 2026-05-29 | Две палитры B3 (классика vs мягкая v9.9); STOP №9 (не деплоить из v9.8 без сверки); `ButtonMenu_Diag` / перья; `run_deploy_gradient_v99.py` + `TobRibbon_v99_current.omobj`. |
| v1.0 | 2026-05-29 | Первая выноска из чата v8.0–v8.3: UUID, RbnBtn, do-trace instance, scalar notify. |
