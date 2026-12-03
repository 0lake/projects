# Данные

Данные в репозиторий не входят: сырые файлы около 600 МБ, промежуточные таблицы около 2 ГБ.

## Сырые данные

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

## Промежуточные таблицы

Блокноты 01 и 02 сохраняют `reviews_clean_v3.csv`, `product_clean_v3.csv`, `data_full_v3.csv`, `reviews_with_se_flags_v3.csv` и `lexicon.csv`. Для перепроверки нужны три из них:

```
data/processed/
├── reviews_with_se_flags_v3.csv
├── product_clean_v3.csv
└── lexicon.csv
```

Небольшие итоговые таблицы обоих этапов уже лежат в `results/`, поэтому графики и тесты работают без скачивания данных.
