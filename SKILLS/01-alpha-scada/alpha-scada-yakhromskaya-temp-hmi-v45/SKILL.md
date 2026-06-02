---
name: alpha-scada-yakhromskaya-temp-hmi-v45
description: >-
  Точки входа по проекту Alpha-SCADA «Яхромская» — Dev Studio и HMI, выкладка
  arm-lab. Перед правкой HMI: VERSIONING_HMI.md; лента TobRibbon: RIBBON_TOBRIBBON_PLAYBOOK.md
  (две палитры B3, v9.9 arm-lab, деплой run_deploy_gradient_v99.py, TobRibbon_v99_current.omobj,
  ButtonMenu_Diag/«Обзор»: тип **без** типового LinearGradient (**v10.6+**), полный деплой → Run:
  `guides/HMI_ARM_LAB_DEPLOY_CANON.json` + `tmp/run_deploy_hmi_arm_lab_from_canon.py`), …\HMI\RIBBON_NAV_VARIANTS.md.
  Плитка ША «Обзор»: **`NameObject`** = **`SHA.SHA`** относительно **`GlobalTcpRoot`** (Path=`root`); не **`Object.SHA.SHA`**. Подписи — **`DiagCS`** `Description`/`Title` в OMX.
---

# Яхромская: навигатор по проекту

## Подъём версий HMI (обязательно перед правкой)

**Канон:** [`VERSIONING_HMI.md`](VERSIONING_HMI.md) — glob → max **(M,N)** → новая папка **`SURST_Yachromskaya vM.N`**, не перезапись.  
**Железное (alwaysApply):** `e:\CURSOR\.cursor\rules\yakhromskaya-hmi-version-single-digit.mdc` — после **`v8.9`** только **`v9.0`**, не `v8.10` / `v8.18`.  
**Общее:** `00_VERSION_BUMP_MANDATORY.md`, `version-bump-before-save.mdc`.

Кратко: **`vX.Y`**, **Y = одна цифра 0…9**; **`v6.9` → `v7.0`**, **не `v6.10`** (как в `00_VERSION_BUMP_MANDATORY`). Линии **`v5.*`** и **`v6.*`** — отдельный max; glob на диске.

---

## Текущая пара (29.05.2026)

| Слой | Продакшен ARM-A | Эталон Windows |
|------|-----------------|----------------|
| **HMI Run** | **v5.9** → `~/Alpha.Project/Run` | `…\HMI\SURST_Yachromskaya v5.9\` |
| **IOS** | **v11.3** → `/opt/Automiq/Alpha.Server/` | `…\DevStudio\SurstLDL_v11.3\` |
| Сервер | ARM-A `192.168.1.10`, ядро **6.1.172** | `ssh arm-lab` |

**Деплой Run:** `E:\CURSOR\tmp\deploy_hmi_v5.9_run.sh` (rsync, без `output/`, restart viewer).

**Деплой только ленты arm-lab (`SURST_Yachromskaya v9.9` → `Run`):** `python E:\CURSOR\tmp\run_deploy_gradient_v99.py` — источник **`E:\CURSOR\tmp\TobRibbon_v99_current.omobj`** (после правок на сервере обновить этот файл `scp` с arm-lab). Подробности: [`RIBBON_TOBRIBBON_PLAYBOOK.md`](RIBBON_TOBRIBBON_PLAYBOOK.md).

### Линейка HMI

| Версия | Суть | Статус |
|--------|------|--------|
| v5.4 | Туннель: **YAAOT** (был JAOT) | `alpha-scada-yakhromskaya-tunnel-hmi` |
| v5.5 | DiagSHO 14 pt полужирный | заморожена |
| v5.8 | Моргание «Диагностика» — **compile error** | **брак** |
| **v5.9** | compile-safe `ButtonMenu_Diag`, Run | **продакшен** |
| v6.2+ | Лента `TobRibbon`: `notifying_uint4_1` + `SetRibbonActive` | рабочая логика |
| **v6.5** | **Вариант A:** полоска (`RibbonBorder`, `do-trace Visible`) | **заморожен эталон A** |
| v7.x–v8.2 | Вариант B3 (градиент) — брак (скрипт, UUID, имена `Button_*`) | не использовать |
| **v8.3** | **B3:** `do-trace Color` на градиенте **в каждом** `RbnBtn_*`, `ButtonMenuRibbon` | **проба arm-lab** |
| **v9.9** | **arm-lab:** лента `TobRibbon` — **мягкий** градиент активной вкладки (`0xff6f7f8f` / `0xffc5d0dc`); деплой `run_deploy_gradient_v99.py`; эталон-снимок `E:\CURSOR\tmp\TobRibbon_v99_current.omobj` | **эталон стенда v9.x**, не путать с v9.8 |
| **v10.0** | Первая папка **v10.x** (ошибочно правилась без bump) | **заморожена** — не редактировать |
| **v10.1** | Ошибочный **`Visible=false`** на типе **`ButtonMenu_Diag`** → «Обзор» без градиента | **заморожена** |
| **v10.2** | Откат **`Visible=true`** на типе Diag; **`RbnBtn_7` LinearGradient ZValue=1** | **заморожена** (статический типовой градиент всё ещё мешал B3 «Обзор») |
| **v10.6** | **`ButtonMenu_Diag.omobj`:** типовой **`LinearGradient_1`** удалён; градиент B3 только в экземпляре на **`TobRibbon`**. Подписи **`ScreenDiag`** (**`DiagSurst_2`**, **`DiagSurst_SHA`**) — **`SubString(Objectname…)`** из IOS. **2026-05-29:** лента «Обзор» проверена на arm-lab. | **эталон ленты + подписей Diag** (не перезаписывать) |
| **v10.7** | Неверный эксперимент: хардкод / полный `Objectname` вместо привязок как в студии | **не использовать** |
| **v11.0** | **`ScreenDiag`:** **`NameObject` = `SHA.SHA`** + **`DiagVariables_SHA._NameObj`**; остальное как **v10.9** | **рабочая линия arm-lab `Run` / workspace** (май 2026) |
| **v10.9** | **`DiagSurst_SHA`:** заголовок = **`Objectname.ValueAsString`** (полный текст из IOS, без `SubString`); **`NameObject` = `Object.SHA.SHA`** — **устарело** для дерева **`root.SHA.SHA`** | заморожена |
| **v10.8** | Копия **v10.7** + **`DiagSurst_2`** / **`DiagSurst_SHA`** из **v10.6**; канон деплоя **`10.8`** | заморожена как промежуточная |
| v6.6+ | Планы C/D | [`RIBBON_TOBRIBBON_PLAYBOOK.md`](RIBBON_TOBRIBBON_PLAYBOOK.md), `…\HMI\RIBBON_NAV_VARIANTS.md` |

### Линейка SurstLDL

| Версия | Суть | Статус |
|--------|------|--------|
| **v11.3** | Актуальная рабочая линия OMX (Яхромская) | **продакшен / правки по умолчанию** |
| v11.4 | Журнал «ШУ СУРСТ-N» | заморозить после сдачи |
| v11.5 | DiagSHO **ШРО** | **брак** |
| **v11.7** | Короткие DiagSho `Щ1.2`; **`DiagCS` ША** — **`Description`/`Title`** как в **v11.3** (подписи HMI «Обзор») | заморожена |
| **v11.8** | DiagSho = Title **с тире**; хроника CLI-сессии; **`DiagCS` ША** — те же **`Description`/`Title`**, что в **v11.3** | **ветка на диске** (не путать с **v11.3** без задачи) |

Цифры **11.x** и **5.x / 6.x** — **разные оси**. Хроника: **`alpha-scada-yakhromskaya-48h-chronicle`**.

## Структура корня проекта

```
Яхромская/SCADA/
├── DevStudio/
│   └── SurstLDL_v11.X/
│       ├── SurstLDL/
│       │   ├── SurstLDL.omx
│       │   └── …
│       └── README_v11.X.md
└── HMI/
    └── SURST_Yachromskaya vM.N/    ← bump: VERSIONING_HMI.md
        ├── objects/DiagSHO_2.omobj
        └── output/SURST_Yachromskaya.ni.binom
```

## Связь Dev Studio ↔ HMI

| В Dev Studio | В HMI | Как связано |
|--------------|-------|-------------|
| `Types.M.Type_FB5secB_M_IOS` | `FB5sec_Mbook` | один узел, разные стороны |
| `original="Yachromskaya.USO_4…Application.SH_4_3.Gr3"` | `_init = "USO_4.SH_4_3.Gr3"` | в HMI путь укорочен |
| `DiagSho` в контейнере PLC | `_init = "USO_N.SHch_1_2.DiagSho"` | подпись плитки = `Comment` DiagSho |

**DiagSHO:** `SKILLS\01-alpha-scada\alpha-scada-yakhromskaya-diagsho\SKILL.md`

## «Обзор» (`ScreenDiag`): плитка ША — `DiagSurst_SHA_1` / `NameObject`

- **`NameObject`** — **не** надпись «ША СУРСТ» и **не** локация: это **суффикс пути** к внутреннему **`SHA`** (где **`DiagCS`**) относительно **`GlobalTcpRoot`**. В **`Global.omobj`** у **`GlobalTcpRoot`** задано **`Path` = `root`**, итоговый путь к сокетам — **`root` + `.` + `NameObject` + `.DiagCS…`** (см. привязки в **`DiagSurst_SHA.omobj`**: `TitleName + ".DiagCS.Info.ObjectName"` и `+ ".DiagCS.Title.Title"`).
- **Канон Яхромская (HMI v11.0+):** в IOS под **`root`** узлы — **`SHA`** (приложение) → **`SHA`** (внутренний контейнер) → **`DiagCS`**. Узла **`Object`** на этом уровне **нет**. В **`ScreenDiag.omobj`** у **`DiagSurst_SHA_1`**: **`NameObject` = `SHA.SHA`**. Значение **`Object.SHA.SHA`** давало бы **`root.Object.SHA.SHA…`** и **пустые** подписи/качество. Одно только **`SHA`** — тоже неверно (нет второго **`SHA`**).
- **`NameObjectMoxa` = `SHA_1`** — отдельный параметр под пути Moxa/скрипт инициализации; **не** заменяет **`NameObject`**.
- **Откуда на экране две строки текста:** с **IOS** — **`Sockets.Info.ObjectName`** по умолчанию от **`Description`** узла **`DiagCS`**; **`Sockets.Title.Title`** — от атрибута **`Title`** того же **`DiagCS`**. Значения в **`SurstLDL_v11.3`** / **v11.7** / **v11.8**; памятка: **`…\SurstLDL_v11.3\SHA_DiagCS_labels_2026-05-29.md`**.
- **HMI v11.0+:** первая строка заголовка плитки ША — **`Objectname.ValueAsString`** (**без** `SubString(12,12)` как у ШУ).

## Выкладка на arm-lab

См. `HANDOVER_SSH_arm-lab.md`:

```powershell
scp ".\SURST_Yachromskaya vM.N.zip" arm-lab:/home/admin/
ssh arm-lab "rm -rf '/home/admin/Alpha.Project/HMI/SURST_Yachromskaya vM.N' && unzip -O UTF-8 -oq '/home/admin/SURST_Yachromskaya vM.N.zip' -d /home/admin/Alpha.Project/HMI/"
```

Скрипты Run: `E:\CURSOR\tmp\deploy_hmi_vM.N_run.sh` — номер **M.N** = уже созданная папка на диске.

## Ключевые узлы

| Узел | Что | Где смотреть |
|------|-----|-------------|
| `root.SHA.SHA.SHU_1..6` | ШУЭС | `mek.xml`, IEC-104 |
| `root.USO_1..4` | шкафы управления освещением | мнемосхемы, DiagSHO |
| `root.USO_4.SH_3_1…` | щиты вестибюля 2 | `Vestibule2_*.omobj` |
| `root.USO_3.SH_2_1…` | щиты вестибюля 1 | `Vestibule1_*.omobj` |

## Связанные скиллы

- **`alpha-scada-yakhromskaya-48h-chronicle`**
- **`alpha-scada-yakhromskaya-diagsho`**
- **`alpha-scada-yakhromskaya-tunnel-hmi`**
- **`alpha-devstudio-cli-headless`**
- **`alpha-hmi-runtime-bin-rebuild`**
- **`moxa-nport-redos-alpha`**

**Watchlist:** `…\Яхромская\SCADA\SCADA_очередь_и_на_что_обратить_внимание.md`

## Лента TobRibbon (обязательно при правке навигации)

**Читать:** [`RIBBON_TOBRIBBON_PLAYBOOK.md`](RIBBON_TOBRIBBON_PLAYBOOK.md) — STOP-лист, канон A/B3, диагностика.  
**Журнал версий:** `E:\CURSOR\WORK_CURSOR\02-Alpha-SCADA\Яхромская\SCADA\HMI\RIBBON_NAV_VARIANTS.md`.

Кратко:

- Экземпляры только **`RbnBtn_1`…`RbnBtn_7`**, не `Button_*` (коллизия с типом `Button_1`).
- **`notifying_uint4_1=idx`** и `notifying_uint4_1 == N` в `do-trace` — **без** `[0]`.
- Градиент B3: `LinearGradient_1` + `do-trace Color` **внутри каждой кнопки** на `TobRibbon`; палитра **«классика»** vs **мягкая v9.9** — см. playbook.
- **`RbnBtn_7` («Обзор», `ButtonMenu_Diag`):** в типе **нет** `LinearGradient_1` (**v10.6+**); на экземпляре на ленте — B3 + нейтральные **`OnClick*`** как у `ButtonMenuRibbon`.
- Новый тип из копии `.omobj` → **уникальные UUID** во всех узлах (дубли с `ButtonMenu` = compile fail).
- Откат UI: **v6.5** + `deploy_hmi_v6.5_run.sh`.

## История скилла

| Версия | Дата | Что |
|--------|------|-----|
| **v5.9** | 2026-05-29 | **HMI v11.0:** префикс ША **`SHA.SHA`** вместо **`Object.SHA.SHA`** (`GlobalTcpRoot`=`root`, в IOS нет **`Object`**); **`VERSIONING_HMI` v4.7**, канон **`11.0`**, **v10.9** заморожена. |
| **v5.8** | 2026-05-29 | **OMX:** атрибуты **`DiagCS`** ША (как в **v11.3**) продублированы в **`SurstLDL_v11.7`** и **`SurstLDL_v11.8`**; таблица линейки **11.x** в скилле поправлена (без дубля **v11.7**). |
| **v5.7** | 2026-05-29 | Раздел **«Обзор» / `DiagSurst_SHA_1`**: канон **`NameObject`** уточнён в **v5.9** → **`SHA.SHA`** (не **`Object.SHA.SHA`**); **`NameObjectMoxa`**; **`DiagCS`** в OMX. |
| **v5.6** | 2026-05-29 | **HMI v10.9:** **`DiagSurst_SHA`** — убран **`SubString(12,12)`** для первой строки (пусто на ША); канон **10.9**, деплой **`HMI_ARM_LAB_DEPLOY_OK`**. **`VERSIONING_HMI` v4.6**. |
| **v5.5** | 2026-05-29 | **IOS:** актуальная линия **`SurstLDL_v11.3`** (правило **`alpha-scada-context` v2.2**); **v11.8** — ветка на диске, не подменять эталон без задачи. |
| **v5.4** | 2026-05-29 | **HMI v10.8:** подписи **`ScreenDiag`** снова как **v10.6** (IOS / `SubString`); **v10.7** отменён; канон **`10.8`**, деплой **`HMI_ARM_LAB_DEPLOY_OK`**; **`VERSIONING_HMI` v4.5**, **`RIBBON` v1.11**; таблица линейки HMI — **v10.8** рабочий Run. |
| **v5.3** | 2026-05-29 | **v10.6 зафиксирована:** проверка «Обзор» на arm-lab; **`scp -r`** сервер → workspace; **`VERSIONING_HMI` v4.3** (остановка на линии). |
| **v5.2** | 2026-05-29 | **Процесс arm-lab:** цикл «стенд первичен» зафиксирован в **`RIBBON_TOBRIBBON_PLAYBOOK` v1.10**; репозиторий — после согласования. |
| **v5.1** | 2026-05-29 | **«Обзор» v10.6:** тип **`ButtonMenu_Diag`** без типового **`LinearGradient_1`**; **`RIBBON_TOBRIBBON_PLAYBOOK` v1.9**, **`VERSIONING_HMI` v4.2**; пояснение «репо ≠ экран» до деплоя **`Run`**. |
| **v5.0** | 2026-05-29 | **Деплой arm-lab:** единый **`HMI_ARM_LAB_DEPLOY_CANON.json`** + **`run_deploy_hmi_arm_lab_from_canon.py`**; чеклист **`HMI_ARM_LAB_DEPLOY_CHECKLIST.md`**; редиректы со старых `run_deploy_hmi_v102…`. **`VERSIONING_HMI` v4.1.** |
| **v4.9** | 2026-05-29 | **Handoff Яхромская:** `guides\HANDOFF_Яхромская_текущая_сессия.md`; скилл **`sergsysth-didactic-beginner-first` v1.3** (память между чатами vs UI чатов); **КАРТА** п.13. |
| **v4.8** | 2026-05-29 | **`VERSIONING_HMI` v4.0:** arm-lab — тот же bump (запрет in-place в замороженных **`v10.0`**/`v10.1`); усиление **`sergsysth-didactic-beginner-first` v1.2** (агент всегда помнит bump). |
| **v4.7** | 2026-05-29 | **v10.2:** исправление «Обзор» белая без градиента (откат **`Visible=false`** на типе **`ButtonMenu_Diag`**); **`v10.1` заморожена**; **`run_deploy_hmi_v102_to_arm_lab.py`**; редирект **v101→v102**. **VERSIONING_HMI v3.9.** |
| **v4.6** | 2026-05-29 | Синхронизация: **`RIBBON_TOBRIBBON_PLAYBOOK`** (формулировки **v10.1** / `ButtonMenu_Diag`), **`RIBBON_NAV_VARIANTS`**, **`PASTE_IN_NEXT_CHAT_…`**, правило **`yakhromskaya-hmi-version-single-digit.mdc`** (ось **v10.x**). Деплой **v10.1** подтверждён (**`HMI_V101_DEPLOY_OK`**). |
| **v4.5** | 2026-05-29 | **Bump v10.1:** канон Run/arm-lab после правок ленты; **`v10.0` заморожена**; **`run_deploy_hmi_v101_to_arm_lab.py`**; редирект со старого `run_deploy_hmi_v10_*.py`. **VERSIONING_HMI v3.8.** |
| **v4.4** | 2026-05-29 | **RIBBON v1.1:** две палитры, STOP №9 (v9.8→v9.9), `ButtonMenu_Diag`, `run_deploy_gradient_v99.py` + `TobRibbon_v99_current.omobj`. **VERSIONING v3.4:** заметка v9.9 + деплой. **Правило** `alpha-scada-context.mdc` v1.5. Handoff: `…\HMI\PASTE_IN_NEXT_CHAT_Yakhromskaya_TobRibbon_arm-lab.md`. |
| **v4.3** | 2026-05-29 | **`RIBBON_TOBRIBBON_PLAYBOOK.md`:** лента v6.5/v8.3, STOP (RbnBtn, UUID, scalar notify, instance do-trace); ссылка в description. |
| **v4.2** | 2026-05-29 | **`VERSIONING_HMI` v3.0:** `v6.9`→`v7.0`, запрет `v6.10` (общий канон bump). |
| v4.1 | 2026-05-29 | VERSIONING v2.0 — только подъём версий. |
| v4.0 | 2026-05-29 | VERSIONING v1.0 (перегружен деплоем). |
| v3.0 | 2026-05-29 | v5.9/v11.3 продакшен; линейки v5.x, v6.x; **v11.8** — соседняя папка на диске (хроника). |
| v2.1 | 2026-05-27 | v11.7 + HMI v5.5. |
| v1.0 | (ранее) | v10.8 / HMI v4.8. |
