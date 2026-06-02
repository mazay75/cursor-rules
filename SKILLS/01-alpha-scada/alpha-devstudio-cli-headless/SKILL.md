---
name: alpha-devstudio-cli-headless
version: "1.2"
description: >-
  Сборка и выгрузка IOS Alpha Dev Studio без GUI: devstudio.cli.exe, SurstLDL.solution,
  rebuild, пути bin/Server, деплой alpha.server.cfg на ARM-A по SSH. Использовать при
  «собери без меня», headless build, выгрузка IOS, alpha.server.cfg, SurstLDL_v11.x.
  Агент не запускает DevStudio.exe — только CLI и scp (v1.2).
disable-model-invocation: true
---

# Alpha Dev Studio: headless build и выгрузка IOS

Опыт сессии **2026-05-27** (Яхромская, **SurstLDL_v11.8**, DiagSHO с тире). Агент может **собрать решение и выложить cfg на ARM-A** без участия пользователя в Dev Studio GUI.

**Важно:** «Открыть Dev Studio» в чате = правка **`SurstLDL.omx`** / проекта на диске + **`devstudio.cli build`** по **`SurstLDL.solution`**. Окно **DevStudio.exe** агентом не запускается (и не нужно для cfg): см. STOP-лист ниже.

## Когда читать этот скилл

- Правки в `SurstLDL.omx` уже сделаны (скриптом или вручную) → нужен **свежий** `alpha.server.cfg` / `history.xml`.
- Пользователь просит **«собери / выгрузи без меня»**.
- После правок **DiagSho**, журнала, портов NPort в OMX — **не** копировать старый cfg и **не** патчить строки в ICED.

## STOP-лист агента

| Запрещено | Почему |
|-----------|--------|
| **`devstudio.cli` + только `SurstLDL.omx-project`** | Build **пустой** (~0 с), cfg не обновляется |
| **Бинарный/текстовый патч `alpha.server.cfg`** | «Критическая ошибка при загрузке дерева сигналов» на станции |
| **`DevStudio.exe /?`**, **`AlphaIOServerConfigurator`** для «тихой» задачи | Открывают **GUI**, блокируют сессию |
| **`deploy --target Yachromskaya.ARM_A.Server`** (без префикса решения) | «Модуль не найден» |
| **Перезапись замороженного `SurstLDL_v11.x`** | Только новая папка **`v11.(n+1)`** + bump (правило `version-bump-before-save`) |

## Канон: только `.solution`

```text
C:\Program Files\Automiq\Alpha.DevStudio\devstudio.cli.exe
```

**Рабочая команда (Windows, PowerShell/cmd):**

```bat
"C:\Program Files\Automiq\Alpha.DevStudio\devstudio.cli.exe" build ^
  --solution-path "E:\CURSOR\WORK_CURSOR\02-Alpha-SCADA\Яхромская\SCADA\DevStudio\SurstLDL_v11.3\SurstLDL.solution" ^
  --action rebuild
```

(Рабочая линия OMX на диске может быть **`SurstLDL_v11.3`** — подставить фактическую папку.)

**Было (пример v11.8):**

```bat
"C:\Program Files\Automiq\Alpha.DevStudio\devstudio.cli.exe" build ^
  --solution-path "E:\CURSOR\WORK_CURSOR\02-Alpha-SCADA\Яхромская\SCADA\DevStudio\SurstLDL_v11.8\SurstLDL.solution" ^
  --action rebuild
```

- **`--action rebuild`** — полная пересборка (после смысловых правок OMX).
- Успех: ~**4–6 с**, предупреждения по адресам — **штатные**, не стопор.
- Альтернатива из PDF: `compile` — для задачи «только cfg после правок IOS» обычно достаточно **`build --action rebuild`**.

Подставить актуальную версию каталога: `SurstLDL_v11.3` / `SurstLDL_v11.8` → следующая **`v11.(n+1)`** при bump папки по регламенту.

## Куда падает результат build

После успешного build (Яхромская, ARM_A Server):

```text
…\SurstLDL_v11.8\SurstLDL\bin\локальная\Yachromskaya\ARM_A\Server\
  alpha.server.cfg    ← ICED, UTF-16-LE для кириллицы
  history.xml
  alarms.xml
  … (json и др. по проекту)
```

**Проверка свежести:** mtime `alpha.server.cfg` сразу после build; опционально скрипт подсчёта строк в cfg (см. ниже).

## Проверка подписей в cfg (DiagSHO / тире)

Не полагаться на grep по бинарнику — использовать probe UTF-8 и UTF-16-LE:

```python
# E:\CURSOR\tmp\probe_alpha_cfg_strings.py — искать пары старый→новый
# Пример ожидания v11.8: Щ1.1→0 вхождений, Щ-1.1→3; ЩММ без тире→0, ЩММ-2→3
```

И **`history.xml`** (текст):

```bash
grep 'SHch_1_1.DiagSho\|SHchMM_2.DiagSho' …/history.xml | grep Description
# Ожидание: Description="Щ-1.1", Description="ЩММ-2"
```

## Деплой на ARM-A без GUI

**SSH:** `ssh arm-lab` → `192.168.1.10`, user `admin` (ключ без пароля). См. `arm-a-npreal2-deploy-session`.

### Надёжный путь (проверено v11.8)

1. **Скопировать** с ПК после build:

   ```powershell
   scp "…\bin\локальная\Yachromskaya\ARM_A\Server\alpha.server.cfg" arm-lab:/tmp/v118_ios/
   scp "…\history.xml" "…\alarms.xml" arm-lab:/tmp/v118_ios/
   ```

2. **Синхронизировать** дерево DevStudio на сервере (не только `/opt`) — **если** на `arm-lab` уже есть зеркало **`…/DevStudio/SurstLDL_v11.x/…/ARM_A/Server`**:

   ```bash
   IOS_DST=/home/admin/Alpha.Project/DevStudio/SurstLDL_v11.8/SurstLDL/bin/локальная/Yachromskaya/ARM_A/Server
   mkdir -p "$IOS_DST"
   cp -a /tmp/v118_ios/* "$IOS_DST/"
   ```

   Если нужной папки **`SurstLDL_v11.3`** на сервере **нет** — шаг зеркала **пропустить**; достаточно копии в **`/opt`** (см. ниже).

3. **Production cfg** + перезапуск (каталог стaging на сервере = тот же, что в п.1, например **`/tmp/v118_ios`** или **`/tmp/ios_v113_yakhromskaya`**):

   ```bash
   RUN=/opt/Automiq/Alpha.Server
   STAGING=/tmp/ios_v113_yakhromskaya
   TS=$(date +%Y%m%d_%H%M%S)
   sudo cp -a "$RUN/alpha.server.cfg" "$RUN/alpha.server.cfg.bak_v11x_$TS"
   sudo cp -a "$STAGING/alpha.server.cfg" "$RUN/alpha.server.cfg"
   sudo cp -a "$STAGING/history.xml" "$RUN/history.xml"
   sudo cp -a "$STAGING/alarms.xml" "$RUN/alarms.xml"
   sudo systemctl restart alpha.server
   sleep 4
   systemctl is-active alpha.server   # → active
   ```

Готовый скрипт (пример): `E:\CURSOR\tmp\install_v118_from_tmp.sh` → `scp` + `bash` на `arm-lab`. Упрощённый вариант без зеркала на диске: **`E:\CURSOR\tmp\deploy_ios_v113_yakhromskaya_arm.sh`** (копия из `/tmp/ios_v113_yakhromskaya` в `/opt`, **2026-05-29**).

### `devstudio.cli deploy` (если настроен агент на станции)

Квалификатор модуля — **с префиксом решения**:

```bat
devstudio.cli deploy ^
  --solution-path "…\SurstLDL.solution" ^
  --target "SurstLDL/Yachromskaya.ARM_A.Server"
```

При ошибке «модуль не найден» — **не зацикливаться**: ручной `scp` + `systemctl restart` (таблица выше).

## Типовой пайплайн агента (OMX → экран)

1. Правка **`SurstLDL.omx`** в новой папке **`SurstLDL_v11.(n+1)`** (домен **`Yachromskaya`** только).
2. **`devstudio.cli build`** по **`SurstLDL.solution`**, `--action rebuild`.
3. Verify: `history.xml` + probe cfg.
4. **`scp`** → ARM-A → `/opt/Automiq/Alpha.Server/alpha.server.cfg` + backup + **`systemctl restart alpha.server`**.
5. HMI **не** меняется, если правили только PLC/DiagSho — плитки читают IOS (`DiagSho.Comment`). Проверка: лента → «Диагностика щитов».

## Связанные скиллы и правила

| Тема | Путь |
|------|------|
| DiagSHO, Title, тире | `alpha-scada-yakhromskaya-diagsho` |
| SSH, NPort, сервисы ARM-A | `arm-a-npreal2-deploy-session` |
| Протокол сессии Alpha | `alpha-scada-session-fasttrack` |
| Контекст Яхромская / версии | `E:\CURSOR\.cursor\rules\alpha-scada-context.mdc` |
| Bump SurstLDL / HMI | `version-bump-before-save.mdc` |

Официальная справка CLI: `SKILLS\PROJECT ИОШНИК И ЯМЛЫ\RECOVERY_FROM_DATA_BATCH\PROJECT_DOCS_EXTRACTED\Альфа-SCADA\Alpha.DevStudio. Руководство пользователя.pdf` (раздел `devstudio.cli`).

## История скилла

| Версия | Дата | Что |
|--------|------|-----|
| v1.2 | 2026-05-29 | Явно: агент **не** запускает **DevStudio.exe** — только **`devstudio.cli` + scp**; пример **`SurstLDL_v11.3`**, деплой в **`/opt`** если нет зеркала **`SurstLDL_v11.3`** на `arm-lab`; скрипт **`deploy_ios_v113_yakhromskaya_arm.sh`**; `history.xml`/`alarms.xml` вместе с cfg. |
| v1.1 | 2026-05-29 | Ссылка на chronicle; антипаттерн `patch_diagsho_cfg_utf16*.py`; install script. |
| v1.0 | 2026-05-27 | Headless build `.solution`, грабли `.omx-project`/патч cfg/deploy target, деплой v11.8 на ARM-A, probe UTF-16. |

## Связь с хроникой

Полный список скриптов и версий IOS/HMI: **`alpha-scada-yakhromskaya-48h-chronicle`** → `reference.md`.
