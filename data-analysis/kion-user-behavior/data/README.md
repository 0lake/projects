# Данные

Анализ работает на выборке `task_data.xlsx` (15 768 строк, 25 столбцов) из открытого датасета
[MTS Kion](https://github.com/MobileTeleSystems/RecTools/tree/main/datasets/KION).
В выборке уже соединены три таблицы исходного датасета: `interactions.csv`, `users.csv` и `items.csv`.

Файл в репозиторий не входит. Положите его сюда:

```
data/task_data.xlsx
```

Нужные столбцы: `user_id`, `item_id`, `total_dur`, `watched_pct`, `content_type`, `rating_kp`, `age`, `income`, `sex`.
Похожую выборку можно собрать самостоятельно: взять взаимодействия из `interactions.csv` и присоединить к ним
`users.csv` по `user_id` и `items.csv` по `item_id`. Тогда `python -m kion_analysis run --data <файл.csv>`.

Итоговые таблицы уже лежат в `results/`, поэтому графики и тесты работают без данных.
