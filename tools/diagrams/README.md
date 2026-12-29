# Диаграммы баз данных и архитектуры

Небольшой генератор SVG для схем в проектах портфолио. Схемы описаны кодом, поэтому их легко поправить и пересобрать в одном стиле: карточки таблиц с типами и ограничениями, ортогональные связи с нотацией «вороньих лапок», инфологические модели в нотации Чена.

| Скрипт | Что рисует |
| --- | --- |
| `article_search.py` | ER и инфологическая модель для [postgresql-article-search](../../data-engineering/postgresql-article-search) |
| `cave_schema.py` | ER и инфологическая модель для [postgresql-cave-schema](../../data-engineering/postgresql-cave-schema) |
| `flat_manager.py` | схема БД и модель классов для [flat-collection-manager](../../java/flat-collection-manager) |
| `area_checker.py` | архитектура и области попадания [web-area-checker](../../java/web-area-checker) |
| `svgkit.py` | общие примитивы: таблица, связь, ромб, легенда, встраивание шрифтов |

## Запуск

```bash
pip install fonttools brotli
cd tools/diagrams
python cave_schema.py
```

Каждый скрипт перезаписывает файлы в папке `docs/` своего проекта. Шрифты Pacifico, Anonymous Pro и Bangers берутся из [`tools/poster/fonts`](../poster/fonts) и встраиваются в SVG подмножеством, поэтому картинка выглядит одинаково на GitHub и локально. Цвета сцены и карточек взяты с обложек проектов, графики в том же стиле рисует [`tools/poster`](../poster).
