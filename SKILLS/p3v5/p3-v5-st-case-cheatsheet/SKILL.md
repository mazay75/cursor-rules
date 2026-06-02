---
name: p3-v5-st-case-cheatsheet
description: Короткий шаблон ST для П3-В5: выбор state по условиям сверху вниз и затем CASE с действиями. Использовать для быстрого старта новых FB.
disable-model-invocation: true
---

# П3-В5 ST CASE Cheatsheet

## Мини-правила

- Комментарии в ST писать на русском.
- Сначала условия выбора `state`, потом `CASE state OF`.
- При `uiMsPerReq = 0` переходить в ошибку конфигурации.

## Быстрый скелет

```st
(* state: 0 Ожидание, 1 Работа, 2 Успех, 3 Авария, 4 Ошибка конфигурации *)

(* 1) Подготовка *)
stepMs := UINT_TO_DINT(uiMsPerReq);
diTimeLimitMs := UINT_TO_DINT(SP_TimeSec) * 1000;

(* 2) Выбор состояния *)
IF xReset THEN
  state := 0;
ELSIF uiMsPerReq = 0 THEN
  state := 4;
ELSIF <условие_ожидание> THEN
  state := 0;
ELSIF <условие_успех> THEN
  state := 2;
ELSIF <условие_авария> THEN
  state := 3;
ELSE
  state := 1;
END_IF;

(* 3) Действия состояния *)
CASE state OF
  0: (* Ожидание *)
    (* ... *)
  1: (* Работа *)
    (* ... *)
  2: (* Успех *)
    (* ... *)
  3: (* Авария *)
    (* ... *)
  4: (* Ошибка конфигурации *)
    sCfgErr := "ERR_UI_MS_PER_REQ_ZERO";
  ELSE
    state := 0;
END_CASE;
```

## Мини-чек перед запуском

- Имена переменных в вычислении/сравнении совпадают.
- Временные уставки оператора остаются в секундах.
- Внутри алгоритма перевод в мс только для вычислений.

