# Старт работы с агентом

**Вы в дереве `E:\CURSOR\SKILLS`** (репозиторий GitHub **`mazay75/cursor-agent-skills`**). Ниже — обязательная цепочка чтения для задач **ИОшника / YAML / 4diac**: первоисточник регламентов — **`E:\CURSOR\IO_ASSISTANT_SKILLS`** (репозиторий **`mazay75/io-assistant-skills`**). Справка и скиллы по **Alpha SCADA как платформе** — в отдельных скиллах (`01-alpha-scada/…`) и на диске **`D:\…\Alpha`** (`alpha-scada-uchebnye-materialy`).

Перед началом любой задачи агент ОБЯЗАН прочитать источники в таком порядке:

1. `E:\CURSOR\IO_ASSISTANT_SKILLS\00_MASTER_PLAYBOOK_IO.md` (канон на диске `E:`; дубликат на GitHub: **`mazay75/io-assistant-skills`**; синхронизация с Яндекс.Диском сейчас не ведётся)
2. `E:\CURSOR\IO_ASSISTANT_SKILLS\12_YAML_PLAYBOOK.md` (в т.ч. раздел **«Горячие метки: ТПУ Лианозово П3-В5»** после правок `lbconf`)
3. `E:\CURSOR\IO_ASSISTANT_SKILLS\13_CONTEXT_RECOVERY_LAST_2_MONTHS.md`
4. `E:\CURSOR\IO_ASSISTANT_SKILLS\Стандарты\*` — **обязательно** в том числе **`00_VERSION_BUMP_MANDATORY.md`** (bump версии при любом изменении: 4diac, ИОшник, YAML и т.д.).
5. `E:\CURSOR\IO_ASSISTANT_SKILLS\15_4DIAC_FORTE_PLAYBOOK.md` — при любой задаче по **4diac / FORTE** (до или вместе с п. 6–7). **Новая поставка П3-В5:** сначала в чате алгоритм словами и код, новая папка `P3_V5_v2.x` только после явного «да» — см. раздел **«Согласование перед новой поставкой П3-В5»** в этом файле.
6. `E:\CURSOR\Клод\01_CORE` (эталоны YAML, `yaml-config-generator`, примеры `.yml`)
7. `E:\CURSOR\Клод\02_ARCHIVE\00_КАРТА_КЛОД_ВАЖНОЕ.md`

После чтения правил:

Канон на ПК с диском `E:`: читать **`E:\CURSOR\IO_ASSISTANT_SKILLS`** и **`E:\CURSOR\Клод`**. Каталог `E:\YandexDisk\Cursor` и прочие копии на Яндекс.Диске при необходимости — **только справочно** (см. правило YAML-канона в `.cursor/rules`).

1. Работать по структуре ИОШНИКА в стиле `v6.2`.
2. Не пропускать адреса и резервы.
3. Для SCADA использовать текущую карту диапазонов.
4. Для YAML брать эталоны только из `Клод\01_CORE`.
5. При **любом** изменении по смыслу — **новая версия** артефакта (см. `Стандарты\00_VERSION_BUMP_MANDATORY.md`); не «тихие» правки.

## Быстрый старт-команда

`Сначала прочитай MASTER_PLAYBOOK, YAML_PLAYBOOK, папку Стандарты (включая 00_VERSION_BUMP_MANDATORY); для 4diac/FORTE — 15_4DIAC_FORTE_PLAYBOOK; затем ядро Клод (01_CORE + карту важного), и начинай задачу. После правок — bump версии по каждому изменённому файлу.`

