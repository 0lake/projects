# Данные

Данные в репозиторий не входят: сырые файлы весят около 600 МБ.

1. Скачайте датасет [Sephora Products and Skincare Reviews](https://www.kaggle.com/datasets/nadyinky/sephora-products-and-skincare-reviews).
2. Положите файлы в `data/raw/`:

```
data/raw/
├── product_info.csv
├── reviews_0-250.csv
├── reviews_250-500.csv
├── reviews_500-750.csv
├── reviews_750-1250.csv
└── reviews_1250-end.csv
```

3. Запустите `python -m sephora_reviews prepare`. Очищенные отзывы сохранятся частями в `data/processed/`, туда же пишется кэш анализа.

Итоговые таблицы уже лежат в `results/`, поэтому графики и тесты работают без скачивания данных.
