# Подъём версий HMI Яхромская (`SURST_Yachromskaya vX.Y`)

**Общий канон для всех проектов:** `E:\CURSOR\IO_ASSISTANT_SKILLS\Стандарты\00_VERSION_BUMP_MANDATORY.md`, правило **`version-bump-before-save.mdc`** (always apply).

**Путь:** `E:\CURSOR\WORK_CURSOR\02-Alpha-SCADA\Яхромская\SCADA\HMI\`

---

## Схема номера (как у ИОшника)

**`Y` — одна цифра `0`…`9`.** После **`v6.9`** следующая — **`v7.0`**, **не** `v6.10`.

| Было | Дальше | Запрещено |
|------|--------|-----------|
| `v6.8` | `v6.9` | — |
| **`v6.9`** | **`v7.0`** | **`v6.10`**, `v6.11` |
| `v5.8` | `v5.9` | — |
| `v5.9` | `v6.0` | `v5.10` |

**Алгоритм:** `(X, Y)` → если `Y < 9` то `(X, Y+1)`, иначе **`(X+1, 0)`**.

Имя папки: **`SURST_Yachromskaya vX.Y`** (пробел перед `v`).

**Не путать** с **`SurstLDL_v11.x`** (IOS) — другая ось.

**Линия ленты TobRibbon (v7.x / v8.x / v9.x):** после **`v8.9`** → **`v9.0`**, **не** `v8.10`, **не** `v8.18` (типичная ошибка агента: «восемнадцатая правка» ≠ канон). После **`v9.9`** → **`v10.0`**, **не** `v9.10`. Папки **`v7.10`**, **`v6.10`**, **`v8.18`** на диске — **ошибочная** нумерация; **не** брать за max+1. Правило Cursor **alwaysApply:** `yakhromskaya-hmi-version-single-digit.mdc`. Регламент ленты: **`RIBBON_TOBRIBBON_PLAYBOOK.md`** в этом каталоге скилла.

---

## Перед правкой HMI

1. **Glob:** `SURST_Yachromskaya v*`
2. Найти **max по канону** (пары `(X,Y)`, Y — одна цифра). Папки **`v6.10`**, **`v6.11`** на диске — **ошибочная нумерация**; после линии **`v6.9`** целевая — **`v7.0`**, не копировать `v6.10`.
3. Линии **5.x** и **6.x** — отдельный max в каждой (если задача про ленту — max в `v6.*` по канону).
4. Копия эталона → правки **только** в **новой** папке; **`exists` → stop**.
5. В ответе — **«Версии в этом ответе»**.

---

## Заморозка

Любая существующая **`… vX.Y`** не перезаписывается. Типичные эталоны: **`v5.9`** (Run продакшен), **`v6.5`** (лента A), **`v8.3`** (лента B3 «классика» в доке), **`v9.9`** (**arm-lab** + **репозиторий** `…\HMI\SURST_Yachromskaya v9.9\`, лента B3 **мягкая** палитра — см. **`RIBBON_TOBRIBBON_PLAYBOOK.md`**). Линия **arm-lab / Run** (май 2026): **`SURST_Yachromskaya v11.0`** — деплой; **`DiagSurst_2`** как **v10.6** (`SubString` под формат ШУ); **`DiagSurst_SHA`** — **`Objectname.ValueAsString`**; у **`DiagSurst_SHA_1`** **`NameObject` = `SHA.SHA`** (база **`GlobalTcpRoot.Path` = `root`**, в IOS нет узла **`Object`** — см. **`SKILL.md`**). Лента B3 / кнопка «Обзор»: эталон правок в дереве — **`v10.6`** (**не** перезаписывать).

**Остановка на версии (2026-05-29):** лента «Обзор» проверена на **`v10.6`**; рабочий полный деплой в **`Run`** — **`v11.0`** (канон **`HMI_ARM_LAB_DEPLOY_CANON.json`** = **`11.0`**). **`v10.9`** заморожена (путь **`Object.SHA.SHA`** без выравнивания под дерево **`root.SHA.SHA`**). Эксперимент **v10.7** с подписями плиток — **отменён**.

**Эталон `v9.9` в репозитории:** `E:\CURSOR\WORK_CURSOR\02-Alpha-SCADA\Яхромская\SCADA\HMI\SURST_Yachromskaya v9.9\` — полная копия с **arm-lab** (`scp -r arm-lab:"/home/admin/Alpha.Project/HMI/SURST_Yachromskaya v9.9" …\HMI\`). Обновлять эту папку только осознанным повторным `scp` со стенда после согласования (не подменять «соседней» версией из репо).

### Единый номер для деплоя в `Run` (чтобы не забыть)

1. **Файл с цифрой** (правится руками после bump): **`E:\CURSOR\WORK_CURSOR\02-Alpha-SCADA\guides\HMI_ARM_LAB_DEPLOY_CANON.json`** — поле **`hmi_folder_version`** (сейчас **`11.0`**).
2. **Скрипт** (подставляет пути сам): **`E:\CURSOR\tmp\run_deploy_hmi_arm_lab_from_canon.py`** → в логе успех **`HMI_ARM_LAB_DEPLOY_OK`**. Если на диске в `…\SCADA\HMI\` есть папка **новее**, чем в JSON, скрипт **завершится с ошибкой** — сначала обновите JSON.
3. **Чеклист по шагам:** **`…\guides\HMI_ARM_LAB_DEPLOY_CHECKLIST.md`**.
4. Старые имена **`run_deploy_hmi_v102_to_arm_lab.py`** / **v101** / **v10** — только **редиректы** на этот же скрипт; **не** дублировать номер версии в новых скриптах.

**Линия ленты arm-lab (историческая строка):** полный деплой в **`Run`** раньше помечался **`HMI_V102_DEPLOY_OK`**; теперь единый маркер — **`HMI_ARM_LAB_DEPLOY_OK`**.

**Сервер arm-lab = тот же канон bump:** правки в **`/home/admin/Alpha.Project/HMI/SURST_Yachromskaya v*`** — только в **новой** папке **`vX.(Y+1)`** после glob max; **запрещено** менять **`TobRibbon.omobj`** (и прочее) **внутри уже замороженной** на диске версии «втихую» (антипример: патч **`v10.0`** после заморозки линии).

**Деплой только `TobRibbon` на arm-lab в `SURST_Yachromskaya v9.9`:** не использовать как источник **`…\SURST_Yachromskaya v9.8\objects\TobRibbon.omobj`** без сравнения `do-trace` (риск яркого синего на вкладках 1–6). Канон снимка для быстрого деплоя: **`E:\CURSOR\tmp\TobRibbon_v99_current.omobj`** (после обновления репо **`v9.9`** имеет смысл копировать оттуда же: `…\v9.9\objects\TobRibbon.omobj` → `tmp\…`); скрипт **`E:\CURSOR\tmp\run_deploy_gradient_v99.py`**.

---

## История

| Версия | Дата | Что |
|--------|------|-----|
| v4.7 | 2026-05-29 | **v11.0:** **`ScreenDiag`** — **`NameObject` = `SHA.SHA`** (не `Object.SHA.SHA`: **`GlobalTcpRoot.Path` = `root`**, IOS — **`root.SHA.SHA.DiagCS`**). **`DiagVariables_SHA`** — **`_NameObj` = `SHA.SHA`**. Канон деплоя **11.0**; **v10.9** заморожена. |
| v4.6 | 2026-05-29 | **v10.9:** **`DiagSurst_SHA`** — первая строка заголовка: **`Objectname.ValueAsString`** вместо **`SubString(...,12,12)`** (для ША СУРСТ иначе пусто). **`DiagSurst_2`** без изменений. Канон деплоя **10.9**; **`HMI_ARM_LAB_DEPLOY_OK`**. |
| v4.5 | 2026-05-29 | **v10.8:** откат **`DiagSurst_2`** / **`DiagSurst_SHA`** к содержимому **v10.6** (подписи ШУ/ЩА — как из Dev Studio: **`SubString(Objectname,12,12)`** + **`LocationTitle`**). Канон деплоя **10.8**; **v10.7** (хардкод) не использовать. |
| v4.4 | 2026-05-29 | ~~**v10.7:**~~ (отменено в **v4.5**) эксперимент с подписями `ScreenDiag` — **не** канон. |
| v4.3 | 2026-05-29 | **Остановка на v10.6** (лента «Обзор» проверена на arm-lab); workspace = **`scp -r`** с **`arm-lab:…/HMI/SURST_Yachromskaya v10.6`**. |
| v4.2 | 2026-05-29 | **arm-lab Run:** рабочая линия **`v10.6`** — **`ButtonMenu_Diag`** без типового **`LinearGradient_1`** (градиент «Обзор» = экземпляр на **`TobRibbon`**); канон **`HMI_ARM_LAB_DEPLOY_CANON.json`** = **`10.6`**; **`RIBBON_TOBRIBBON_PLAYBOOK` v1.9**. |
| v4.1 | 2026-05-29 | **Деплой без хардкода:** `guides/HMI_ARM_LAB_DEPLOY_CANON.json` + `tmp/run_deploy_hmi_arm_lab_from_canon.py` (предупреждение, если на диске папка новее JSON); чеклист `HMI_ARM_LAB_DEPLOY_CHECKLIST.md`; старые `run_deploy_hmi_v10*_…` → редирект. Маркер успеха: **`HMI_ARM_LAB_DEPLOY_OK`**. |
| v4.0 | 2026-05-29 | **arm-lab = канон bump:** явный запрет in-place правок в замороженных **`v10.0`**/`v10.1` на сервере; напоминание агенту; усиление скилла **`sergsysth-didactic-beginner-first` v1.2**. |
| v3.9 | 2026-05-29 | **Bump v10.2:** откат **`ButtonMenu_Diag`** типового градиента **`Visible=true`** + **`RbnBtn_7` ZValue=1**; **`v10.1` заморожена**; деплой **`run_deploy_hmi_v102_to_arm_lab.py`**; **v101**-скрипт → редирект **v102**. |
| v3.8 | 2026-05-29 | **Bump HMI:** **`v10.1`** = копия **`v10.0`** (канон правок ленты + `ButtonMenu_Diag`); **`v10.0` заморожена**; деплой **`run_deploy_hmi_v101_to_arm_lab.py`**; старый **`run_deploy_hmi_v10_*.py`** → редирект на v10.1. |
| v3.7 | 2026-05-29 | **`v10.0` в репо:** копия **`v9.9`** (не v9.8); в **`TobRibbon.omobj`** — «Обзор»: полный neutral Brush/Pen как Ribbon + **`LinearGradient_1.ZValue=50`**. |
| v3.6 | 2026-05-29 | **`v9.9` в репозитории:** полная папка со **arm-lab** (`…\HMI\SURST_Yachromskaya v9.9`); эталон **`TobRibbon_v99_current.omobj`** синхронизировать с **`v9.9\objects\TobRibbon.omobj`**. |
| v3.5 | 2026-05-29 | После **`v9.9`** → **`v10.0`** (не `v9.10`); эталон **v9.9** заморожен; рабочая линия **v10.0** (`RIBBON_NAV_VARIANTS`: «Обзор» + ZValue градиента). |
| v3.4 | 2026-05-29 | **v9.9 arm-lab:** заморозка в списке эталонов; деплой `TobRibbon` — не из **`v9.8`** без сверки; **`TobRibbon_v99_current.omobj`**, `run_deploy_gradient_v99.py`. |
| v3.3 | 2026-05-29 | PDF-инструкции HMI — только `WORK_CURSOR\02-Alpha-SCADA\guides\`, имена `Инструкция_*`, сборка pandoc+Edge (`alpha-scada-instruction-filenames.mdc`). |
| v3.2 | 2026-05-27 | Правило **`yakhromskaya-hmi-version-single-digit.mdc`** (alwaysApply); явный запрет **v8.18**. |
| v3.1 | 2026-05-29 | Ось **v8.x** ленты; эталоны v6.5 / v8.3; ссылка на **RIBBON_TOBRIBBON_PLAYBOOK**. |
| v3.0 | 2026-05-29 | **`v6.9`→`v7.0`**, запрет `v6.10`; убрана ошибочная «двузначная minor». |
| v2.0 | 2026-05-29 | Только bump (без деплоя). |
| v1.0 | 2026-05-29 | Первая выноска. |
