# Воспроизведение результатов LAJ-Prototype

Версия **v1.0.0** · [Репозиторий GitHub](https://github.com/i1-ivan/LAJ-Prototype) · [MIT для кода](LICENSE).

Команды выполняются в каталоге `LAJ-Prototype`. Клонирование и запуск из ZIP описаны в [инструкции](Запуск.md).

Инструкция относится к автономному пересчёту численных результатов отчёта. Используются сохранённые ответы LLM, опубликованные данные GPT-4o Mini и эталоны. Запросы к моделям не выполняются. Команды приведены для Windows PowerShell из корня проекта на Python 3.11.9. Ключ и установка сторонних пакетов для них не требуются. [Запуск](Запуск.md)

В независимом окружении Python 3.11.9 все 151 проверки прошли до и после установки `gigachat==0.2.4` и `PyYAML==6.0.2` из локальных wheel-пакетов. Выходные файлы полного пересчёта совпали побайтно.

## Полное воспроизведение

```powershell
python scripts/reproduce.py
```

Сценарий берёт экспертные оценки из `dataset/jira_coverage_ground_truth.csv`, контрольные оценки сторонних примеров из `external/ground_truth.csv`, исходные результаты из `experiments/` и демонстрационные входы из `data/`. Он пересчитывает основу таблиц 3–12, включая 20 этапов перекрёстной проверки, параметры исторического подбора для контроля и оценки отдельных сторонних примеров. Результаты записываются в `runs/reproduced/`.

**151 успешная проверка** означает совпадение с ожидаемыми показателями и проверяемыми архивными данными. В число проверок входят расчёты из CSV и JSON, переобработка взвешенных ответов, состав разбиений, веса и индивидуальные прогнозы. `data/expected_experiments.json` читается для сверки после записи вычисленных показателей. Сравнение учитывает округление опубликованных чисел до четырёх знаков.

В `verification.json` статус `passed` означает отсутствие расхождений. При `mismatch` изучите список `differences` с именем проверки, ожидаемым и фактическим значениями. Сценарий возвращает код 1, вычисленные таблицы остаются доступны. Ошибка входного файла или выходного каталога даёт диагностику CLI. Для повтора укажите новый путь.

```powershell
python scripts/reproduce.py --output runs/reproduced-repeat
```

## Демонстрация

```powershell
python scripts/demo.py
```

| Часть | Исходные данные | Контрольный результат |
|---|---|---|
| Метрики | `data/demo_predictions.csv` и `data/demo_truth.csv` | MAAE 4, APS 96, PMR 40%, CMR 80%, ECR@1 80%, SR 100%, среднее число попыток 1,2. |
| Иллюстративный пример раздела 2.7 | `data/illustration/` | Веса 0,35 / 0,35 / 0,2 / 0,1. Обучающая ошибка 1 → 0 п.п., проверочная 0 → 1 п.п. |
| Сохранённые ответы Ultra | ID 1–3 из `experiments/main/weighted/weighted_ultra_100.json` | MAAE 7 п.п. |

Демонстрация записывает метрики, подобранные веса, сетку, прогнозы и результаты повторной обработки в `runs/demo/`. Параметр `--output` позволяет повторить её без изменения первого вывода. [Команда повторного запуска](Запуск.md#2-проверка-программы-и-результатов)

## Опубликованные результаты GPT-4o Mini

Пять опубликованных CSV из `experiments/reference/gpt4o-mini/r1/` … `r5/` сопоставляются с экспертным эталоном основного корпуса. Полный сценарий также читает сохранённые сводки `metrics.json`. Эти файлы достаточны для всех проверок GPT-4o Mini. Для повторения расчёта каждого прогона выполните:

```powershell
$truth = 'dataset/jira_coverage_ground_truth.csv'
foreach ($i in 1..5) {
    python main.py analyze --input "experiments/reference/gpt4o-mini/r$i/jira_coverage_gpt-4o-mini.csv" --truth $truth --output "runs/manual/gpt4o-mini/r$i.json"
    if ($LASTEXITCODE -ne 0) { throw "Ошибка расчёта GPT-4o Mini, прогон $i" }
}
```

MAAE по прогонам равны **5,94 / 6,05 / 6,19 / 6,10 / 6,09** п.п. Полный сценарий сохраняет строки прогонов в `tables/gpt4o_mini.csv` и средние по пяти прогонам в `gpt4o_mini_summary.json`. Контрольные значения составляют MAAE **6,074**, APS 93,926, PMR 32,6%, CMR 56,8% и ECR@1 96,6%. MAAE включена в таблицу 5 отчёта.

## Прямые режимы original и neutral

В `experiments/main/direct/` хранятся восемь независимых прогонов. Для каждой модели есть файлы `<имя>_original_r1.json` и `<имя>_neutral_r1.json`, соответствующие CSV и архивные сводки метрик. Прямые режимы пересчитываются из записанных итоговых процентов.

```powershell
$truth = 'dataset/jira_coverage_ground_truth.csv'
foreach ($model in 'gigachat2','gigachat2pro','gigachat2max','gigachat3ultra') {
    foreach ($mode in 'original','neutral') {
        $stem = "${model}_${mode}_r1"
        python main.py analyze --input "experiments/main/direct/${stem}.json" --truth $truth --output "runs/manual/direct/${stem}.json"
        if ($LASTEXITCODE -ne 0) { throw "Ошибка расчёта $stem" }
    }
}
```

| Модель | Original MAAE, п.п. | Neutral MAAE, п.п. | Успехов Original / Neutral |
|---|---:|---:|---:|
| GigaChat-2 | 5,4545 | 9,7500 | 99 / 100 |
| GigaChat-2-Pro | 5,9091 | 5,3500 | 99 / 100 |
| GigaChat-2-Max | 7,1000 | 8,0500 | 100 / 100 |
| GigaChat-3-Ultra | 7,9500 | 8,8000 | 100 / 100 |

Всего **798 из 800** успешных оцениваний. Полный сценарий формирует таблицу 3 и добавляет MAAE в таблицу 5. Значения в таблице 3 LaTeX округлены до двух знаков.

## Взвешенные прогоны

Исходные JSON трёх прогонов находятся в `experiments/main/weighted/`. `replay` проходит по сохранённым попыткам и вычисляет итог с записанными в журнале весами. В полных прогонах это исходный вектор 0,4 / 0,3 / 0,2 / 0,1.

```powershell
$truth = 'dataset/jira_coverage_ground_truth.csv'
foreach ($model in 'pro','max','ultra') {
    $folder = "runs/manual/weighted/$model"
    python main.py replay --input "experiments/main/weighted/weighted_${model}_100.json" --output $folder
    if ($LASTEXITCODE -ne 0) { throw "Ошибка replay: $model" }
    python main.py analyze --input "$folder/replay.csv" --truth $truth --output "$folder/metrics.json"
    if ($LASTEXITCODE -ne 0) { throw "Ошибка подсчёта метрик: $model" }
}
```

| Модель | MAAE, п.п. | Успехов из 100 |
|---|---:|---:|
| Pro | 10,8586 | 99 |
| Max | 14,5208 | 96 |
| Ultra | 5,5400 | 100 |

Для каждого вручную воспроизведённого прогона создаются `replay.json`, `replay.csv` и `metrics.json`. Полный сценарий сверяет статусы, проценты и число попыток с архивом и формирует таблицы 4 и 5.

## Перекрёстная проверка

В пяти блоках `random5fold` с `seed=42` веса подбираются на обучающих ID и оцениваются на отложенных. Для каждого из 100 входных ID существует один проверочный блок. Сетки насчитывают 34 комбинации при минимуме веса 0,1 и 26 при дополнительном `--max-deviation 0.1`.

```powershell
$truth = 'dataset/jira_coverage_ground_truth.csv'
foreach ($model in 'pro','max','ultra') {
    python main.py cross-validate --input "experiments/main/weighted/weighted_${model}_100.json" --truth $truth --seed 42 --min-weight 0.1 --output "runs/manual/cv/$model"
    if ($LASTEXITCODE -ne 0) { throw "Ошибка перекрёстной проверки: $model" }
}
python main.py cross-validate --input experiments/main/weighted/weighted_ultra_100.json --truth $truth --seed 42 --min-weight 0.1 --max-deviation 0.1 --output runs/manual/cv/ultra-bounded
```

| Серия | Успехов | MAAE до подбора, п.п. | MAAE после подбора, п.п. |
|---|---:|---:|---:|
| Pro | 99 | 10,8586 | **10,6768** |
| Max | 96 | 14,5208 | **13,9583** |
| Ultra | 100 | 5,5400 | **5,7450** |
| Ultra с ограничением отклонения | 100 | 5,5400 | **5,7100** |

Проверочные ID у моделей одинаковы, однако число успехов в блоках Pro и Max различается. Объединённая MAAE равна $\sum_k n_k\operatorname{MAAE}_k / \sum_k n_k$, где $n_k$ — число успешных оценок в блоке. Так каждый успешный объект имеет одинаковый вклад. При равном числе успехов формула совпадает с простым средним по блокам.

Каждая серия сохраняет `summary.json` и `folds.csv`. Внутри `fold-N/` лежат ID, веса и ошибки в `summary.json`, `grid.csv`, прогнозы в `predictions.csv` и графики `maae.svg`, `weights.svg`. Полный сценарий сравнивает все 20 этапов с `experiments/main/cross-validation/` и собирает таблицы 6–9. Ограниченная серия сохранена отдельно в `tables/cv_ultra_bounded.csv`, её агрегат есть в `summary.csv`.

## Контрольные прогоны Pro и Ultra

Для подбора на сохранённых частных оценках используется файл `experiments/additional/splits/random70.json`. Для Pro применяется исторический минимум 0,05 и получаются веса 0,4 / 0,2 / 0,2 / 0,2. Для Ultra минимум 0,1 даёт 0,7 / 0,1 / 0,1 / 0,1. Пример отдельного пересчёта подбора и анализа сохранённых контрольных ответов:

```powershell
$truth = 'dataset/jira_coverage_ground_truth.csv'
$split = 'experiments/additional/splits/random70.json'
python main.py optimize --input experiments/main/weighted/weighted_pro_100.json --truth $truth --split $split --min-weight 0.05 --output runs/manual/control/pro-fit
python main.py optimize --input experiments/main/weighted/weighted_ultra_100.json --truth $truth --split $split --min-weight 0.1 --output runs/manual/control/ultra-fit
python main.py analyze --input experiments/additional/control/pro/control.json --truth $truth --output runs/manual/control/pro-metrics.json
python main.py analyze --input experiments/additional/control/ultra/weighted_ultra_control_30.json --truth $truth --output runs/manual/control/ultra-metrics.json
```

Для парного сравнения в таблице 10 используйте `python scripts/reproduce.py`. Сценарий объединяет исходные и контрольные оценки по общим успешно оценённым ID и записывает индивидуальные сравнения в `controls/` вместе со сводками подбора.

| Вариант | Pro, 29 ID | Ultra, 30 ID |
|---|---:|---:|
| Исходные частные оценки и веса | 10,2069 | 5,7667 |
| Те же частные оценки с подобранными весами | 9,9310 | 6,1000 |
| Сохранённые ответы моделей с подобранными весами | 9,6552 | 6,2000 |

## Сторонние примеры

ID 1001 — Swagger Petstore с контрольной оценкой 25%, ID 1002 — GitHub REST API со 100%. Эти оценки отражают долю выполненных критериев приёмки. В `experiments/additional/external/direct/` сохранены прямые прогоны, в `pro/` и `ultra/` — взвешенные. Чтобы собрать все конфигурации и индивидуальные результаты, выполните полный сценарий. Пример отдельного анализа обоих взвешенных файлов:

```powershell
$truth = 'external/ground_truth.csv'
python main.py analyze --input experiments/additional/external/pro/weighted_external_2.json --truth $truth --output runs/manual/external/pro-weighted.json
python main.py analyze --input experiments/additional/external/ultra/weighted_ultra_external_author.json --truth $truth --output runs/manual/external/ultra-weighted.json
```

| Модель | Original MAAE, п.п. | Neutral MAAE, п.п. | Weighted MAAE, п.п. |
|---|---:|---:|---:|
| GigaChat-2 | 37,5 | 17,5 | — |
| GigaChat-2-Pro | 8,5 | 21,0 | 19,5 |
| GigaChat-2-Max | 17,5 | 21,0 | — |
| GigaChat-3-Ultra | 7,5 | 7,5 | 13,0 |

Взвешенные оценки Petstore / GitHub равны 58% / 94% для Pro и 50% / 99% для Ultra. Таблица 11 содержит детали Ultra; отдельный CSV `external_weighted_details.csv` включает обе модели. Пустая ячейка weighted в таблице 12 означает отсутствие такой конфигурации.

## Соответствие таблицам отчёта

Пути CSV относятся к `runs/reproduced/`. Для каждой таблицы указаны входы из проекта.

| Таблица | Содержание | Источник | Выходной CSV | Раздел |
|---|---|---|---|---|
| 3 | Точность и надёжность original и neutral | `experiments/main/direct/` и основной эталон | `tables/table_03_direct.csv` | [Прямые режимы](#прямые-режимы-original-и-neutral) |
| 4 | Многокритериальное оценивание | `experiments/main/weighted/` и основной эталон | `tables/table_04_weighted.csv` | [Взвешенные прогоны](#взвешенные-прогоны) |
| 5 | Сравнение MAAE режимов с GPT-4o Mini | `experiments/reference/gpt4o-mini/`, прямые и взвешенные прогоны | `tables/table_05_comparison.csv` | [GPT-4o Mini](#опубликованные-результаты-gpt-4o-mini) |
| 6 | Проверочные блоки Pro | `weighted_pro_100.json`, основной эталон, `seed=42` | `tables/table_06_cv_pro.csv` | [Пять блоков](#перекрёстная-проверка) |
| 7 | Проверочные блоки Max | `weighted_max_100.json`, основной эталон, `seed=42` | `tables/table_07_cv_max.csv` | [Пять блоков](#перекрёстная-проверка) |
| 8 | Проверочные блоки Ultra | `weighted_ultra_100.json`, основной эталон, `seed=42` | `tables/table_08_cv_ultra.csv` | [Пять блоков](#перекрёстная-проверка) |
| 9 | Обобщённая проверочная MAAE | Пересчитанные блоки Pro, Max и Ultra | `tables/table_09_cv_summary.csv` | [Пять блоков](#перекрёстная-проверка) |
| 10 | Контрольное сравнение по общим ID | `experiments/additional/control/`, `experiments/additional/splits/random70.json`, основные weighted-прогоны | `tables/table_10_controls.csv` | [Контроли](#контрольные-прогоны-pro-и-ultra) |
| 11 | Частные оценки внешних примеров Ultra | `experiments/additional/external/ultra/`, `external/ground_truth.csv` | `tables/table_11_external_ultra.csv` | [Сторонние примеры](#сторонние-примеры) |
| 12 | MAAE на сторонних примерах | `experiments/additional/external/`, `external/ground_truth.csv` | `tables/table_12_external.csv` | [Сторонние примеры](#сторонние-примеры) |

Общая таблица — `summary.csv`, численные результаты — `results.json`, подтверждение сверки — `verification.json`, краткий итог — `reproduction.txt`. SVG каждого подбора находятся в `cross-validation/<серия>/fold-N/`.

## Исторические материалы

Сохранённые материалы включают эксперименты итогового отчёта и данные для проверки программы. Для таблицы 10 используются общее разбиение 70/30, исторический подбор Pro с минимумом 0,05 и подбор Ultra с минимумом 0,1. Контрольный прогон Pro и его взвешенные оценки сторонних примеров восстановлены из архива передачи проекта. Сценарий проверяет эти данные вместе с остальными результатами. [Происхождение и контрольные суммы](THIRD_PARTY_NOTICES.md)
