---
name: alpha-scada-yakhromskaya-48h-chronicle
version: "1.0"
description: >-
  Хроника работ по Яхромской ~27–29.05.2026: диски/клон, HMI v5.4→v5.9, IOS v11.4→v11.8,
  DiagSHO, туннель YAAOT, devstudio.cli, preflight. Индекс «что делали» — читать при
  «напомни за сутки», «что не забыть», продолжении сессии без контекста.
disable-model-invocation: true
---

# Яхромская: хроника 27–29.05.2026 (индекс для агента)

**Назначение:** единая карта работ за ~48 ч. Детали — в узких скиллах и `reference.md` этого каталога.

**Живой watchlist:** `E:\CURSOR\WORK_CURSOR\02-Alpha-SCADA\Яхромская\SCADA\SCADA_очередь_и_на_что_обратить_внимание.md`

## Текущая линия (после сессии)

| Слой | Продакшен ARM-A | Эталон на ПК |
|------|-----------------|--------------|
| **HMI Run** | **v5.9** (`~/Alpha.Project/Run`) | `…\HMI\SURST_Yachromskaya v5.9\` |
| **IOS** | **v11.8** (`/opt/Automiq/Alpha.Server/alpha.server.cfg`) | `…\DevStudio\SurstLDL_v11.8\` |
| **Ядро** | 6.1.172 | — |

**Заморожено / брак:** HMI **v5.8** (compile error `ButtonMenu_Diag`), **v5.5–v5.7** заморожены; IOS **v11.5** (ШРО), **v11.7** (короткие подписи без тире).

## Хронология (кратко)

| Когда | Тема | Результат | Скилл / артефакт |
|-------|------|-----------|------------------|
| 27.05 | Два SSD на arm-lab: какой на объект | **sda=I944** — эталон (`keep-screen-on`, v5.3); **sdb=H935** — клон/дом | `alpha-scada-arm-a-disk-clone` |
| 27–28.05 | Clonezilla, `ro_redos_clone`, emergency | Регламент + §13 в мануале **v1.7** PDF | `КЛОНИРОВАНИЕ_…`, `CLONEZILLA_…`, guides v1.7 |
| 28.05 | Индикаторы связи HMI | **Крест в круге** = TCP; **!** справа = RTU | `guides\Памятка_HMI_индикаторы_…_v1.0.md` |
| 28.05 | Туннель: групповое аварийное | **JAOT** → **YAAOT** в `TonnelLighting_1` | **HMI v5.4** → `alpha-scada-yakhromskaya-tunnel-hmi` |
| 28.05 | Журнал «Сильноточная сторона» | Не баг HMI — ответ PLC `cmdFB10secAlarm` | tunnel-hmi + Dev Studio v11.3 |
| 28.05 | Журнал: «Сурст ШУ 1» | **SurstLDL_v11.4** → «ШУ СУРСТ-N» | `fix_yachromskaya_journal_names.py` |
| 28.05 | DiagSHO подписи | v11.5 брак **ШРО**; v11.6 Title; v11.7 короткие; **v11.8 с тире** | `alpha-scada-yakhromskaya-diagsho` |
| 28.05 | HMI DiagSHO шрифт | v5.5 → v5.6 (12pt) → v5.7; **v5.9** без моргания «Диагностика» | `alpha-hmi-runtime-bin-rebuild`, navigator |
| 28.05 | Preflight перед объектом | v5.9 OK; **sdb нет** — клон заблокирован | `PREFLIGHT_ARM-A_2026-05-28_v5.9.md` |
| 28.05 | Очистка sdb H935 | `wipe_sdb_arm.sh` — приёмник под Clonezilla | disk-clone |
| 29.05 | IOS v11.8 без GUI | **devstudio.cli** + `.solution`; **не патчить cfg** | `alpha-devstudio-cli-headless` |
| 29.05 | Деплой v11.8 | cfg в `/opt`, **alpha.server active** | install_v118_from_tmp.sh |

## Узкие скиллы (куда углубляться)

| Задача | Скилл |
|--------|--------|
| Диски, серийники, Clonezilla, wipe sdb | `alpha-scada-arm-a-disk-clone` |
| Headless build / выгрузка IOS | `alpha-devstudio-cli-headless` |
| DiagSHO, Щ/ШРО, v11.x | `alpha-scada-yakhromskaya-diagsho` |
| Туннель, YAAOT, групповое управление | `alpha-scada-yakhromskaya-tunnel-hmi` |
| Пути, версии HMI/OMX, Run | `alpha-scada-yakhromskaya-temp-hmi-v45` |
| SSH, NPort, preflight | `arm-a-npreal2-deploy-session` |
| `.ni.binom`, viewer, Run | `alpha-hmi-runtime-bin-rebuild` |
| Протокол сессии | `alpha-scada-session-fasttrack` |

## Скрипты (канон путей)

Полная таблица: **`reference.md`** в этой папке. Частые:

- `E:\CURSOR\tmp\deploy_hmi_v5.9_run.sh` — Run ← v5.9
- `E:\CURSOR\tmp\preflight_arm_a_full_v59.sh`
- `E:\CURSOR\tmp\fix_diagsho_dash_v11_8.py` — OMX v11.8 + history/alarms
- `E:\CURSOR\tmp\install_v118_from_tmp.sh` — cfg на ARM-A
- `E:\CURSOR\WORK_CURSOR\02-Alpha-SCADA\Яхромская\tmp\fix_yachromskaya_journal_names.py`

## STOP-лист сессии (не повторять)

1. **Щ → ШРО** на DiagSHO (v11.5).
2. **Патч `alpha.server.cfg`** строками — только build Dev Studio.
3. **`devstudio.cli`** с одним `.omx-project` без `.solution`.
4. **Два SSD с одним LVM** в одной загрузке без отключения исходника.
5. **Править замороженный** `_vX.Y` — только bump.
6. **v5.8 в Run** — не компилируется.

## История скилла

| Версия | Дата | Что |
|--------|------|-----|
| v1.0 | 2026-05-29 | Индекс 48 ч: диски, HMI v5.4–5.9, IOS v11.4–11.8, CLI, preflight. |
