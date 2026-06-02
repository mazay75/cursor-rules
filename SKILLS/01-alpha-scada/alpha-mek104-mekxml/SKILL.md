---
name: alpha-mek104-mekxml
description: >-
  Правка карты МЭК-104 в Alpha (mek.xml) — синхронизация node-path с моделью
  IOS, переименования USO_* ↔ SHU_*, замены DiagCS-сокетов с сохранением IOA,
  устранение дубликатов IOA в хвосте файла. Использовать при правке адресов
  МЭК-104, при появлении в карте «дичи» с устаревшими путями, при переходе
  на новую поставку SurstLDL и сверке станций со ссылочной моделью SurstLDL.omx.
---

# Карта МЭК-104 в Alpha (`mek.xml`)

## Где это и из чего состоит

Каждая привязка к линии IEC-60870-5-104 в Alpha описана в `<station>/mek.xml`:

```xml
<item Binding="Introduced">
  <node-path>root.<Station>.<Section>.<USO>.<SH>.<Gr>.inGr.KMStatus</node-path>
  <station>1</station>
  <address>5097</address>
  <protocoltype>30</protocoltype>
</item>
```

| Поле | Что это |
|------|---------|
| `node-path` | путь к сокету в дереве сервера Alpha |
| `station` | адрес ASDU линии (Common Address) |
| `address` | IOA (Information Object Address) |
| `protocoltype` | тип ASDU (`30` = `M_SP_TB_1` дискрет, `45` = `C_SC_NA_1` команда, и т.п.) |

Источник истины для путей — модель `SurstLDL.omx` той же версии Dev Studio
(её `<ct:object original="...">` задаёт каноническую структуру дерева).

## Типичные сценарии правок

### 1. USO_*  →  SHU_*  (Яхромская, ШУЭС под `root.SHA.SHA`)

В IOS объекты ШУЭС для Яхромской — это `root.SHA.SHA.SHU_1..6`. Старые
выгрузки могли использовать ошибочное `root.SHA.SHA.USO_1..4` для тех же
сокетов (`inSHUES.*`, `NoLink.Err`, `Agrr.AgrrAckCmd.*`). Замена:

```
root.SHA.SHA.USO_  →  root.SHA.SHA.SHU_   (с сохранением номера)
```

IOA при этом **не меняется**. Если выше по файлу уже есть `SHU_1..4` с
теми же IOA (5097–5139) — хвост с `USO_*` это **дубликат**, надо
**удалить**, оставив одну каноническую привязку на `(station, address)`.

### 2. DiagCS: несуществующие сокеты `G1Alarm` / `G1ABStatus` / ...

В типе `Sockets.inDiagCS` сокетов `G1Alarm` / `G1ABStatus` / `G2Alarm` /
`G2ABStatus` нет. Реально существуют `G1LowBattery`, `G1BatteryLine`,
`G2LowBattery`, `G2BatteryLine`. **IOA сохраняем** (требование линии 104):

| IOA | Было | Стало |
|-----|------|-------|
| 5052 | `G1Alarm` | `G1LowBattery` |
| 5053 | `G1ABStatus` | `G1BatteryLine` |
| 5056 | `G2Alarm` | `G2LowBattery` |
| 5057 | `G2ABStatus` | `G2BatteryLine` |

`protocoltype` остаётся `30`.

### 3. Дубликаты IOA в конце файла

После повторного экспорта/правки DevStudio иногда «дописывает» в конец
`mek.xml` блок с устаревшими путями (например, старые `USO_*`) при том,
что вверху уже есть актуальные. Признак — **одни и те же IOA встречаются
дважды**. Лечится так же: удалить хвост-дубликат, в логе зафиксировать
причину.

## Стандартный пайплайн правки

```
- [ ] 1. Сделать резервную копию mek.xml (из обвязки версионирования).
- [ ] 2. grep по проблемным путям: rg "root\.SHA\.SHA\.USO_" mek.xml
- [ ] 3. Убедиться по SurstLDL.omx, что нужная ветка существует
       (rg 'original=".*\.(SHU|USO)_' SurstLDL.omx).
- [ ] 4. StrReplace replace_all=true с подстановкой одной за другой пары
       (USO_1 → SHU_1, USO_2 → SHU_2, ...).
- [ ] 5. Пересчитать вхождения после: rg "USO_" mek.xml | wc -l == 0.
- [ ] 6. Записать в RENAME_PATCH_LOG.txt: дата, что и почему меняли,
       счётчики ДО/ПОСЛЕ.
- [ ] 7. Поднять версию артефакта (см. правило version-bump-mandatory).
```

Лог правок лежит рядом с проектом, например:
`E:\CURSOR\WORK_CURSOR\02-Alpha-SCADA\Яхромская\SCADA\DevStudio\SurstLDL_v10.X\RENAME_PATCH_LOG.txt`.

## Проверка адресной карты на консистентность

| Проверка | Команда |
|----------|---------|
| Уникальность пары `(station,address)` | `rg -o '<address>([0-9]+)</address>' -r '$1' mek.xml \| sort \| uniq -d` |
| Нет ли запрещённых старых префиксов | `rg "root\.SHA\.SHA\.USO_" mek.xml` |
| Сверка путей с моделью | для каждого `node-path` искать `original="..."` в `SurstLDL.omx` |

Любой результат у первых двух команд **не пустой → ошибка**, надо
исправлять до прогрузки на сервер.

## Карта типов ASDU (часто встречающиеся)

| Код | Имя | Назначение |
|-----|-----|------------|
| 1 | M_SP_NA_1 | дискрет (без метки времени) |
| 30 | M_SP_TB_1 | дискрет (CP56Time2a) |
| 9 | M_ME_NA_1 | NVA (нормированная аналог.) |
| 36 | M_ME_TF_1 | float + время |
| 45 | C_SC_NA_1 | однопозиционная команда |
| 46 | C_DC_NA_1 | двухпозиционная команда |
| 51 | C_BO_NA_1 | bitstring 32 |
| 100 | C_IC_NA_1 | общий опрос |

## Связанные скиллы

- `alpha-scada-platform` — общий контекст Alpha (домен/сервер/HMI).
- `validate-scada-addressing` — валидация адресной матрицы ИОшник↔YAML↔104.
- `alpha-hmi-runtime-bin-rebuild` — после правки `mek.xml` сервер сам
  подхватывает изменения, **не** требует пересборки HMI.
