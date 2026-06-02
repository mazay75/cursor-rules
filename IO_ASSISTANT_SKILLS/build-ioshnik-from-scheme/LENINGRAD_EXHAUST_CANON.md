# Канон сигналов вытяжек — Ленинградский вокзал

**Источник истины:**  
`E:\CURSOR\WORK_CURSOR\ОБЪЕКТЫ\Ленинградский вокзал\СИСТЕМЫ\вентиляция\Сводка_сигналов_вытяжки_Ленинградский_v1.2.xlsx`  
(лист **Сводный_список_MW** — правки пользователя 2026-05-20).

**Область:** все типы вытяжек в `…\СИСТЕМЫ\вентиляция\` — **В**, **ВВр**, **ВМО** (80 шкафов).

---

## Правило

1. **Имя сигнала (var)** и **наименование** — строго по канону для данного **`%MW`**.
2. **Один var → один %MW** во всех ИОшниках (проверка `validate_exhaust_canon.py`).
3. **Dual-fan (ВВр):** I2 = `ВВр`; моточасы `wEH01/wEH11/wEM01` + `wEH02/wEH12/wEM02`; fan2-адреса `%MW1.5…1.9`, `%MW33…35`, `%MW5.x`.
4. **Single-fan (В, ВМО):** `wEH0/wEH1/wEM0`; **не заполнять** пустые ячейки сетки %MW fan2.
5. **Переименования legacy:** см. `LEGACY_VAR` (`xRemote`→`xStatusRemote`, `xStatusPower`→`xStatusU`, …).

---

## Пайплайн применения

```text
apply_exhaust_canon(main)
→ renumber_column_a
→ rebuild_asdu_from_main (если есть АСДУ)
→ apply_medium_borders
→ repair_workbook_section_headers
→ validate_exhaust_canon_workbook  →  save только при []
```

**Пакет:** `batch_apply_exhaust_canon.py` — bump **`перечень сигналов …_vX.Y`** для каждого шкафа.

---

## Модули

| Файл | Назначение |
| --- | --- |
| `leningrad_exhaust_canon.py` | Загрузка v1.1, apply, detect dual-fan |
| `validate_exhaust_canon.py` | Pre-save gate |
| `batch_apply_exhaust_canon.py` | Пакет по всем шкафам |

---

## Связь с ВВр

Для **ВВр** канон v1.1 **заменяет** этalon naming v2.10 для **имён и текстов**.  
Пайплайн dual-fan MW (`patch_vvr_dual_fan_mw`) — только если меняется **карта адресов**, не тексты.

---

## Bump версии

**Железное правило** (как `00_VERSION_BUMP_MANDATORY.md`):

- Младший разряд **`Y`** в **`_vX.Y`** — только **`0`…`9`**.
- **`v1.9` → `v2.0`**, **`v2.9` → `v3.0`** — **никогда** `v1.10`, `v2.10`, `v2.11` в имени перечня/сводки.
- Код: **`ioshnik_version.py`** (`next_version_path`, `latest_version_path`).

## История

| Дата | Что |
| --- | --- |
| 2026-05-20 | Канон Сводка v1.2; batch; validate |
| 2026-05-20 | Bump **Y=0…9**, v1.9→v2.0 (не v1.10) — `ioshnik_version.py` |

