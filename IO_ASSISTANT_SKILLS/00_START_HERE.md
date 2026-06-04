# Старт работы с агентом

**Канон ИОшник / YAML / 4diac** — дерево **`E:\CURSOR\IO_ASSISTANT_SKILLS`**. Версионируется отдельно от коллекции Cursor Skills в **`E:\CURSOR\SKILLS`** (репозиторий GitHub **`mazay75/cursor-agent-skills`**). Синхронизация этого канона на GitHub: **`mazay75/io-assistant-skills`**. Не путать с продуктовой справкой Alpha SCADA (она у вас на `D:\…\Alpha` и в скиллах Alpha).

Перед началом любой задачи агент ОБЯЗАН прочитать источники в таком порядке:

1. `E:\CURSOR\IO_ASSISTANT_SKILLS\00_MASTER_PLAYBOOK_IO.md` (канон на диске `E:`; дубликат на GitHub: **`mazay75/io-assistant-skills`**; синхронизация с Яндекс.Диском сейчас не ведётся)
2. `E:\CURSOR\IO_ASSISTANT_SKILLS\12_YAML_PLAYBOOK.md` (полный YAML-регламент; в т.ч. раздел **«Горячие метки: ТПУ Лианозово П3-В5»** после правок `lbconf`). При узкой задаче **только YAML** (`conf*.yml`, lbconf) сначала: **`E:\CURSOR\IO_ASSISTANT_SKILLS\yaml-how-to-build\SKILL.md`** («Как собирать ямл-файл»), затем этот плейбук.
3. `E:\CURSOR\IO_ASSISTANT_SKILLS\13_CONTEXT_RECOVERY_LAST_2_MONTHS.md`
4. `E:\CURSOR\IO_ASSISTANT_SKILLS\Стандарты\*` — **обязательно** в том числе **`00_VERSION_BUMP_MANDATORY.md`** (bump версии при любом изменении: 4diac, ИОшник, YAML, поставочный PDF из Markdown и т.д.).
5. `E:\CURSOR\IO_ASSISTANT_SKILLS\15_4DIAC_FORTE_PLAYBOOK.md` — при любой задаче по **4diac / FORTE** (до или вместе с п. 6–7). **Новая поставка П3-В5:** сначала в чате алгоритм словами и код, новая папка `P3_V5_v2.x` только после явного «да» — см. раздел **«Согласование перед новой поставкой П3-В5»** в этом файле. **ШСАУ-В1и / `lbV_Lv`:** актуальная линия **`V1i_v*`**, путь к проекту и zip — **§10**; **вытяжки ЛенВокзала (тройка перечень + YAML + 4diac, проход программ после массовых правок)** — **§10.1**; путаница имён **`Sub_Alarm_Exh`** / **`_Exh`** — **§11** того же плейбука.
6. `E:\CURSOR\Клод\01_CORE` (эталоны YAML, `yaml-config-generator`, примеры `.yml`)
7. `E:\CURSOR\Клод\02_ARCHIVE\00_КАРТА_КЛОД_ВАЖНОЕ.md`
8. **Ленинградский вокзал (вытяжки):** `E:\CURSOR\IO_ASSISTANT_SKILLS\build-ioshnik-from-scheme\SKILL.md` — **`scheme_pdf_pick`**, типы **В / Вг / ВМО**, фаза **схема↔перечень↔YAML↔4diac**, затем **`LENINGRAD_CUSTOMER_IOSCHNIK.md`** (ИОшник для заказчика); **«Сводка» vs заказчик:** `…\вентиляция\00_ЧТО_ТАКОЕ_СВОДКА.md`. **Общение:** `E:\CURSOR\.cursor\rules\agent-user-communication-ru.mdc`.

После чтения правил:

Канон на ПК с диском `E:`: читать **`E:\CURSOR\IO_ASSISTANT_SKILLS`** и **`E:\CURSOR\Клод`**. Каталог `E:\YandexDisk\Cursor` и прочие копии на Яндекс.Диске при необходимости — **только справочно** (см. правило YAML-канона в `.cursor/rules`).

1. Работать по структуре ИОШНИКА в стиле `v6.2`.
2. Не пропускать адреса и резервы.
3. Для SCADA использовать текущую карту диапазонов.
4. Для YAML брать эталоны только из `Клод\01_CORE`.
5. При **любом** изменении по смыслу — **новая версия** артефакта (см. `Стандарты\00_VERSION_BUMP_MANDATORY.md`: **glob**, **`vX.Y`**, **Y=0…9**, **`v6.9`→`v7.0`**, **не `v6.10`**; правило **`version-bump-before-save.mdc`** — always apply); не «тихие» правки.
6. Методички **Markdown → PDF** (титул LaTeX, поставка `…_vX.Y.pdf`): скилл `E:\CURSOR\SKILLS\06-docs-pipeline\md-to-pdf-pandoc-edge\SKILL.md` и при обучающем стиле — `E:\CURSOR\SKILLS\06-docs-pipeline\didactic-tech-writing\SKILL.md` — в паре с bump `revision` и именем PDF.

## Быстрый старт-команда

`Сначала прочитай MASTER_PLAYBOOK, YAML_PLAYBOOK, папку Стандарты (включая 00_VERSION_BUMP_MANDATORY); для 4diac/FORTE — 15_4DIAC_FORTE_PLAYBOOK; для Markdown→PDF-поставки — SKILLS\06-docs-pipeline\md-to-pdf-pandoc-edge; затем ядро Клод (01_CORE + карту важного), и начинай задачу. После правок — bump версии по каждому изменённому файлу.`

