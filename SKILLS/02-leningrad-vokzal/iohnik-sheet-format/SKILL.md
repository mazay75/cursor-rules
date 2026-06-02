---
name: iohnik-sheet-format
description: >-
  Оформление листов перечня сигналов (ИОшник): шапка A1, лист АСДУ, freeze_panes,
  medium-границы MW-слов и модулей I/O, заголовки секций. Use when building or
  batch-updating IOSHNIK xlsx, rebuild_asdu_from_main, apply_medium_borders, or
  fixing Excel layout for Leningradskiy vokzal and other IO projects.
version: 1.5
---

# Оформление ИОшника (Excel)

## Когда читать

- Сборка или правка **`перечень сигналов <система>_vX.Y.xlsx`**
- Пересборка **АСДУ** (`rebuild_asdu_from_main`)
- Жалобы на «раздутая шапка», «закреплена Статусы», «нет жирных линий между словами»
- Перед **save** любого ИОшника после insert_rows / copy_worksheet

**Связанные скиллы:** `build-ioshnik-from-scheme` (полный playbook), `leningrad-exhaust-signal-canon` (имена/vars), `leningrad-v1i-logicbox-deploy` (прошивка V1i на ноуте). **Маршрут Ленинград вентиляция:** `WORK_CURSOR\ОБЪЕКТЫ\Ленинградский вокзал\.cursor\МАРШРУТ_ВЕНТИЛЯЦИЯ_СКИЛЛЫ.md` **§2c** (Excel перечня в общей карте скиллов).

## Обязательный pipeline перед save

```text
apply_exhaust_canon / правки основного листа
  → ensure_mw_bit_grid_simple(main)   # MW0/1/2 и MW4/5: биты 0…15 — НЕ удалять
  → renumber_column_a
  → rebuild_asdu_from_main(..., style_ref=load_etalon_asdu_style())  # НЕ self-reference
  → apply_medium_borders(main, last_col=8)
  → repair_workbook_section_headers(wb)
  → renumber_column_a                 # финальный pass после insert_rows
  → validate + bump → atomic save
```

**Не вызывать** `apply_medium_borders` на листе **АСДУ** с `last_col=9` — сетка A:F, тип G2/H2 без рамок (см. `rebuild_asdu_sheet`).

Утилиты: **`E:\CURSOR\IO_ASSISTANT_SKILLS\build-ioshnik-from-scheme\`**

| Файл | Назначение |
| --- | --- |
| `ensure_mw_bit_grid.py` | Сетка бит 0…15 в Статусах/Авариях |
| `rebuild_asdu_sheet.py` | АСДУ из основного листа |
| `apply_medium_borders.py` | Жирные границы |
| `batch_apply_exhaust_canon.py` | Пакет 79 шкафов Ленинград |

---

## Шапка A1 (основной лист)

- Merge **A1:H1** — **ровно 2 строки текста:** (1) система, (2) объект.
- **Запрещено** в A1: версия файла, %MW, YAML, даты, третья строка.
- Строка **2**: TCP/RS485 в **A2:H2**; **I2** — тип (`В`, `Вг`, `В(ПЧ)`, `ВВр`, …); **J2** — Modbus RTU (синхрон с АСДУ **H2**).

## Сетка бит %MW (основной лист)

**Жёстко:** в **Статусах** — **`%MW0`, `%MW1`, `%MW2`**: строки **`%MWx.0` … `%MWx.15`** подряд (резервные биты без наименования/var, адрес в кол. F, R в кол. G).  
В **Авариях** — **`%MW4.0`…`%MW4.15`**, затем **`%MW5.0`…`%MW5.15`**.

- **Не удалять** пустые битовые строки; `scrub_unresolved_mw_rows` — только **Уставки/Команды**, только `%MWx` без `.y`.
- **`ensure_mw_bit_grid_simple(main)`** — после `apply_dual_fan_mw`, **до** `apply_exhaust_canon`.
- **Medium-bottom** слова — на **`.15`**, не на `.12` при пропуске `.13–.15`.

## Строки данных — шрифт и выравнивание

Модуль **`apply_main_data_styles.py`** — в конце pipeline (до/после `rebuild_asdu_from_main`):

| Колонка | Выравнивание | Шрифт |
| --- | --- | --- |
| A (№) | center | **Arial 9** |
| B (наименование) | **left** | Arial 9 |
| C (имя var) | **center** | Arial 9 |
| D, E, F, G | center | Arial 9 |
| H (примечание) | center / left+wrap если текст | Arial 9 |

**Не** оставлять **Calibri 11** (дефолт Excel на `insert_rows`) и **Courier** на отдельных vars — это артефакт копирования, не канон.

## xAlarmStop — примечание на DI (строка «Аварийный стоп»)

- Модуль **`xalarm_stop_remark.py`**, функция **`apply_xalarm_stop_remark(main)`** — в **конце** `finalize_*`.
- На строке **DI** с `xAlarmStop`: текст примечания в **кол. H**, **`wrap_text=True`**, **`vertical=top`**, **`row_dimensions[row].height`** ≈ **3×15.75 pt** (под ширину кол. H ~40).
- Жёлтый **`#FFEB9C`** — на **всех** строках `xAlarmStop` (Входы + Аварии %MW4.3).

## Шапка A1 (лист АСДУ)

- **A1:F1** — 3 строки: система / **АСДУ** / объект.
- **A2:F2** — строка связи (как на основном).
- **G1/H1** — «Тип:» / «Адрес Modbus RTU:»; **G2/H2** — значения с основного листа.
- **Высоты строк 1–3 (жёстко, этalon V0.5 v2.2):** **60.75 / 15.75 / 38.25** — функция `apply_asdu_header_heights()`.
- **Стиль:** `style_ref=load_etalon_asdu_style()` — **никогда** `style_ref=asdu` (self-reference раздувает шапку).

## Закрепление области (freeze_panes)

| Лист | freeze | ySplit | Что закреплено |
| --- | --- | --- | --- |
| **Основной** | `A4` | 3 | строки 1–3 (шапка + заголовки колонок) |
| **АСДУ** | `A4` | 3 | то же; **«СТАТУСЫ» (стр. 4+) прокручивается** |

Функция: `apply_asdu_freeze_panes()` в `rebuild_asdu_sheet.py`.

**Антипаттерн:** `A5` / `ySplit=4` — секция «Статусы» остаётся на экране при прокрутке (неправильно).

## Заголовки секций

- Merge **A:H** (основной) или **A:F** (АСДУ); высота **21**; заливка + жирный; **center** H+V.
- После `insert_rows` / unmerge — **`repair_workbook_section_headers(wb)`**.

## Жирные (medium) границы

Остальная сетка — **thin**, как строка данных «Входы».

### 1. Входы / Выходы — физические модули

| Граница | Где |
| --- | --- |
| **medium-top** | первая строка **нового** модуля (A2 → A3) |
| **medium-bottom** | **последняя** строка модуля перед сменой модуля |

### 2. Статусы / Аварии / Параметры (АСДУ) — **только битовая раскладка**

Жирные линии **только** если адрес в формате **`%MWx.y`** (слово расписано по битам).

| Граница | Условие |
| --- | --- |
| **medium-top** | строка **`%MWx.0`** или первый бит слова на усечённом АСДУ |
| **medium-bottom** | **`%MWx.15`** или **последний бит** этого слова в таблице |

**Не ставить medium** на строках **`%MW30`**, **`%MW16`**, **`%MW7`** и т.п. — слово **целиком**, без `.y`. Только **thin**.

### 3. Секции «Уставки» / «Команды»

Строки с **`%MWx`** (числовое слово) — **без** medium-рамки слова.

### Проверка

```python
from apply_medium_borders import apply_medium_borders, scan_border_issues
apply_medium_borders(ws, last_col=8)                    # основной
apply_medium_borders(ws, last_col=6, scada_col=4)       # АСДУ
assert not scan_border_issues(ws, ...), issues
```

После **`insert_rows`**, **`copy_worksheet`**, batch — **повторный** прогон.

---

## Лист АСДУ — содержимое

- **6 колонок A:F** (№, Наименование, Имя, Адрес в СКАДе, R/W, Примечание).
- Секции: **СТАТУСЫ → АВАРИИ → УСТАВКИ → КОМАНДЫ** (на основном «Статусы» → «Параметры» в хвосте статусов — моточасы).
- **Только** `rebuild_asdu_from_main` — не править АСДУ вручную.
- Колонка **«Примечание»** в данных — пустая (если заказчик не просил иное).

## Заказческий файл — лист СВОДКА

Эталон: **`Таблица_сигналов_ОЗЭП_Столбово_v6.2.xlsx`**

- Строка 1: merge A:D — только **нижняя thin**.
- Строки 2+: **thin** со всех сторон у каждой ячейки A:D.

---

## Чек-лист перед save

- [ ] A1 основной — 2 строки; A1 АСДУ — 3 строки (+ «АСДУ»).
- [ ] Высоты АСДУ R1–R3: 60.75 / 15.75 / 38.25.
- [ ] `freeze_panes = A4`, ySplit=3 (основной и АСДУ).
- [ ] `scan_border_issues` = 0 на обоих листах.
- [ ] Medium **не** на `%MWx` без `.y`.
- [ ] Medium на границах модулей I/O и битовых слов.
- [ ] `repair_workbook_section_headers` выполнен.
- [ ] Bump **`_vX.Y`** + atomic save через `tmp/_wb_atomic_<uuid>.xlsx`.

---

## История

| Версия | Дата | Что |
| --- | --- | --- |
| 1.5 | 2026-05-31 | Ссылка на **`МАРШРУТ_ВЕНТИЛЯЦИЯ_СКИЛЛЫ.md` §2c** в карте скиллов Ленинграда. |
| 1.4 | 2026-05-20 | **Стили данных:** `apply_main_data_styles` — Arial 9, B left, C/F/G center; АСДУ после rebuild. |
| 1.3 | 2026-05-20 | **xAlarmStop:** `xalarm_stop_remark.py` — wrap + высота строки примечания на DI; batch по 80 шкафам. |
| 1.2 | 2026-05-20 | **Сетка бит 0…15:** `ensure_mw_bit_grid_simple`; запрет scrub битовых строк; АСДУ без `apply_medium_borders(9)`; финальный `renumber` после repair. |
| 1.1 | 2026-05-20 | Уточнение: medium **только `%MWx.y`**; `%MWx` целиком — strip medium; batch проверяет `scan_border_issues`. |
| 1.0 | 2026-05-20 | Свод правил из сессии Ленинград: шапка АСДУ, freeze, medium для битовых слов, pipeline batch. |
