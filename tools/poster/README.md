# Стиль графиков

`poster.py` рисует графики проектов в том же мире, что и обложки: зернистый фон с цветными бликами, рукописный заголовок с тенью, «экран» в толстой рамке, машинописные подписи и комиксовая вспышка для главного числа. У каждого проекта своя палитра, снятая с его обложки.

```python
from poster import Poster

fig = Poster("Без контракта уйти легко", "Доля ушедших по типу контракта", "telco", (12, 7), burst="×15")
ax = fig.ax(left=.6, bottom=.8)
fig.bars(ax, [0, 1, 2], [43, 11, 3], fig.p["c"][0])
fig.save("chart.png")
```

Скрипты проектов находят модуль сами, по пути `tools/poster` в корне репозитория. Нужны numpy, matplotlib и Pillow.

Шрифты в `fonts/`: Pacifico, Anonymous Pro, Bangers и Dela Gothic One, все под лицензией [SIL Open Font License 1.1](https://openfontlicense.org).
