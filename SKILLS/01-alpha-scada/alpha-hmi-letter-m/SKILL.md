---
name: alpha-hmi-letter-m
description: >-
  Создание и отладка элемента "буква М" (символ метро на станции) в HMI-проекте
  Alpha.HMI. Покрывает связку Dev Studio (SurstLDL.omx) и HMI (.omobj), типы
  FB5sec_Mbook / ModeLetterM_type / LetterM_type_1Phase, путь к узлу
  USO_X.SH_Y_Z.GrN, отладку серой буквы в баннере. Использовать, когда речь
  про букву М, символ метро, ШУС-СУРС, мнемосхему вестибюля Alpha.
---

# Буква М в Alpha.HMI

## Контекст

«Буква М» — это группа управления питанием литеры **«М»** (символ метро) на
вестибюле станции. На стороне SCADA это **обычный групповой объект**
питания (тот же `Type_FB5secB_PLC`), но в IOS-аспекте он переопределён в
**`Type_FB5secB_M_IOS`** — добавляет сокеты `inM` (`Auto`, `Mode`),
ссылку на `Type_M` (`Execute`, `_Auto`, `_mode`, `_Remote`) и формулу
`source-code` команды.

В HMI это:

- **виджет на мнемосхеме вестибюля** — `FB5sec_Mbook` (сам корпус с узким
  верхом-полосой `LeftRectMbook` и большим нижним квадратом
  `RemoteRectMbook`), плюс кнопка `CmdButtonM`;
- **иконка в баннере (TopRibbon)** — пара `LetterM_type_1Phase`
  (силуэт буквы «М») + `ModeLetterM_type` (зелёный/жёлтый квадратик с буквой
  Р/М/А под силуэтом).

## Где что лежит (Яхромская как пример)

| Слой | Файл / узел | Что искать |
|------|-------------|------------|
| Dev Studio | `Yachromskaya/SHA/SurstLDL.omx` | `<ct:object name="Gr3" ... base-type="Types.M.Type_FB5secB_M_IOS" original="Yachromskaya.USO_4.Crate1.USO_4.Application.SH_4_3.Gr3"/>` |
| Тип в OMX | то же | `<ct:type name="Type_FB5secB_M_IOS" base-type="FB5sec.Type_FB5secB_IOS" ...>` с биндом `inM.*` к `_Type_M.*` |
| HMI мнемосхема | `objects/Vestibule2_2.omobj` | `Fb10sec_29` с `base-type="FB5sec_Mbook"`, `_init = "USO_4.SH_4_3.Gr3"` |
| HMI типы | `objects/FB5sec_Mbook.omobj`, `LeftRectMbook.omobj`, `RemoteRectMbook.omobj`, `FormMbook.omobj`, `CmdButtonM.omobj` | определения вида |
| HMI баннер | `objects/TobRibbon.omobj` | `LetterM_type_2`, `ModeLetterM_type_2` с `_init = "USO_4.SH_4_3.Gr3"` |

## Как создать букву М в новом узле

Чек-лист:

```
- [ ] 1. В Dev Studio: переопределить тип группы на Type_FB5secB_M_IOS
       (или Type_FB5secA_M_IOS / FB5secC_M_IOS / FB10sec*_M_IOS — по фазе).
- [ ] 2. Убедиться, что в OMX есть r:ref на _Type_M и binds inM.* → _Type_M.*.
- [ ] 3. Перегенерировать карту IEC и привязки (если объект отдаёт по 104).
- [ ] 4. На мнемосхеме (Vestibule*.omobj) поменять base-type у виджета
       группы на FB5sec_Mbook (или FB10secB_Mbook), сохранить _init
       и координаты.
- [ ] 5. В TobRibbon добавить пару LetterM_type_*Phase + ModeLetterM_type
       с _init = "USO_X.SH_Y_Z.GrN" (тот же путь, что у виджета).
- [ ] 6. Поднять версию HMI (vX.Y -> vX.(Y+1)).
- [ ] 7. Перевыложить на сервер и перезапустить alpha.hmi.viewer
       (см. скилл alpha-hmi-runtime-bin-rebuild).
```

## Что РЕАЛЬНО видит оператор и как это читать

`FB5sec_Mbook` рисует 4 элемента в одной плитке 160×160:

| Элемент | Координаты внутри плитки | От чего цвет/текст |
|---------|--------------------------|--------------------|
| `LeftRectMbook` (узкая полоса слева сверху) | 20,55..70,70 | `inGr.KMStatus` (true → зелёная, false → красная, NoLink → серая) |
| `RightRectFB4sec` (узкая полоса справа сверху) | 90,55..140,70 | `QF/SF` статусы из `inGr` |
| `RemoteRectMbook` (большой квадрат слева снизу) | 10,85..70,145 | `inSw.Remote` / `inSw.Manual` / `inM.Auto`, текст «Р»/«М»/«А» |
| `CmdButtonM` (большой квадрат справа снизу) | 90,85..150,145 | `inCmd.cmd` (false → зелёный, true → чёрный, штатный «коричневый» Brown — это базовый цвет кнопки управления) |

Иконки `sun.png` / `timing.png` поверх кнопки появляются при
`Auto=true && Remote=true && Mode∈{0,2,1}` соответственно — это режим
автоматики «по солнцу» / «по таймеру».

## Баннер (TopRibbon): почему буква М серая

Серая буква в баннере при включённом контакторе — самая частая жалоба.
Логика подсветки в `LetterM_type_1Phase`:

```
(KMStatusMain.Quality >= 192 && KMStatusMain.Value == true)
|| (KMStatusRed.Quality >= 192 && KMStatusRed.Value == true)
→ красный градиент
```

Подписка `KMStatusMain.Path = _init + ".inGr.KMStatus"`, источник —
`unit.Global.GlobalTcpRoot`. Если буква серая, причины по убыванию частоты:

1. **Старый `output/<project>.ni.binom`** — самая частая. Сорсники в HMI
   правильные, а скомпилированная для рантайма версия не пересобрана. См.
   скилл `alpha-hmi-runtime-bin-rebuild`.
2. **Несколько designer'ов на разных версиях** проекта — пишут в общую
   `output/` или мешают viewer'у. См. чистку в том же скилле.
3. **Неверный `_init`** в баннере (например, `USO_3.SH_4_2.Gr5` вместо
   нужного) — буква подписывается на чужой узел, статус приходит «не тот».
4. **Качество подписки `< 192`** (не `Good` и не `Local Override`).
   Проверять в Alpha Explorer на узле `root.<station>.<USO>.<SH>.<Gr>.inGr.KMStatus`.
5. **В IOS не переопределён тип на `_M_IOS`** — тогда у узла нет сокета
   `inM`, баннер на части параметров «застревает» на default-expr (серый).

## Быстрая отладка по тегам

В Alpha.HMI Explorer открыть `root.<station>.<USO>.<SH>.<Gr>` и посмотреть:

```
inGr.KMStatus     — true/false, Quality 192 = реальная связь, 216 = override
inSw.Remote       — должен быть true для разрешения управления
inSw.Manual       — false при штатном дистанционном
inM.Auto          — true в авторежиме (sun/timing появятся)
inM.Mode          — 0 (по солнцу) / 1 (по таймеру) / 2 (расширенное)
NoLink.Err        — false (если true — ШУ оффлайн)
InfoComment.ObjectComment — должен совпадать с подписью на схеме («Символ "М"»)
```

`Quality 216 = Local Override` означает, что значение **форсировано**
оператором/симулятором; `192 = Good` — реальный сигнал. Для буквы М
важно, чтобы хотя бы `inGr.KMStatus` шёл с качеством `>= 192`.

## Версионирование

При любой правке Letter M (типы IOS, мнемосхема, TopRibbon) **обязательно**
поднимать версию по правилу `00_VERSION_BUMP_MANDATORY` (см. правило
`ioshnik-preflight-and-scada`):

- HMI: каталог `SURST_<Station> v4.X` → `v4.(X+1)`;
- Dev Studio (SurstLDL): `SurstLDL_v10.X` → `v10.(X+1)` если правка
  затрагивает OMX.

## Связанные скиллы

- `alpha-hmi-runtime-bin-rebuild` — рестарт viewer и пересборка `.ni.binom`,
  без этого свежие правки не видны в рантайме.
- `alpha-mek104-mekxml` — если буква М торчит в IEC-104, надо синхронно
  обновить `mek.xml`.
- `alpha-scada-platform` — общие принципы Alpha (домен/сервер/HMI/RedOS).
