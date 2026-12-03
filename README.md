<div align="center">

<img src="assets/banner.svg?v=13" alt="Oleg Sadovnikov: business and product analytics, data analysis, ML" width="100%">

<br>

[![Telegram](https://img.shields.io/badge/Telegram-@ollogi-1f6b4a?style=flat-square&labelColor=c4f08f&logo=telegram&logoColor=06150f)](https://t.me/ollogi)
[![Resume](https://img.shields.io/badge/Resume-Google%20Drive-1f6b4a?style=flat-square&labelColor=c4f08f&logo=googledrive&logoColor=06150f)](https://drive.google.com/drive/folders/1k8JxVXoA4IyDKNency-2qoXDov1iHgMl)
[![ITMO](https://img.shields.io/badge/ITMO-Business%20Informatics-1f6b4a?style=flat-square&labelColor=c4f08f)](https://itmo.ru)

<p align="center"><a href="#проекты"><b>Проекты</b></a> · <a href="#инструменты"><b>Инструменты</b></a> · <a href="#структура"><b>Структура</b></a> · <a href="#связаться"><b>Связаться</b></a></p>

</div>

---

## Привет, я Олег

Учусь на 4 курсе бизнес-информатики в Университете ИТМО. Я бизнес-продуктовый аналитик: смотрю на продукт через экономику бизнеса, проверяю гипотезы на данных, пишу требования, проектирую API и планирую A/B-тесты.

Здесь 15 проектов: продуктовая аналитика, статистика и текст-майнинг, инженерия данных, машинное обучение, Java и математика в коде. У большинства есть тесты и CI, а в учебных работах я отдельно проверяю методику и честно пишу, где исходные выводы не подтвердились.

## Проекты

| Проект | Область | Стек |
|---|---|---|
| [Т-Путешествия: трекер цен](./tbank-intensive) | продуктовая аналитика, PRD, A/B | R, Python, OpenAPI |
| [Telco Churn](./ml/telco-churn-prediction) | прогноз оттока | scikit-learn, SHAP |
| [Сеть персонажей Resident Evil](./data-analysis/resident-evil-network) | сетевой анализ | R, igraph |
| [Кто и как смотрит KION](./data-analysis/kion-user-behavior) | статистические тесты | pandas, SciPy |
| [Ингредиенты и жалобы на кожу](./data-analysis/sephora-reviews-text-mining) | текст-майнинг, NLP | pandas, Snowball, PMI |
| [Семейство ARIMA: ВВП США](./ml/arima-gdp-forecasting) | временные ряды | sktime, statsmodels |
| [Spark ETL](./data-engineering/spark-etl-star-schema) | ETL, витрины | Spark, PostgreSQL, ClickHouse, MongoDB |
| [Article Search](./data-engineering/postgresql-article-search) | проектирование БД | PostgreSQL, PL/pgSQL |
| [Flat Manager](./java/flat-collection-manager) | клиент-сервер | Java, JDBC |
| [Area Checker](./java/web-area-checker) | веб на двух стеках | Servlets, JSF |
| [Complex Plane](./math/complex-plane-fractals) | фракталы, конформные отображения | NumPy |
| [Породы коз](./data-engineering/web-scraping-goat-breeds) | веб-скрейпинг | BeautifulSoup |
| [Cave Schema](./data-engineering/postgresql-cave-schema) | проектирование БД | PostgreSQL |
| [Фильмы: кластеризация](./data-analysis/movies-cleaning-clustering) | очистка и кластеризация | R, scikit-learn |
| [Тарифы медстрахования](./ml/health-insurance-rate-modeling) | классификация и регрессия | scikit-learn |

<table>
  <tr>
    <td width="46%">
      <a href="./tbank-intensive">
        <img src="tbank-intensive/assets/banner.svg?v=12" alt="T-Travel Price Tracker" width="100%">
      </a>
    </td>
    <td>
      <h3><a href="./tbank-intensive">Т-Путешествия: трекер цен с учётом привилегий Т-Премиум</a></h3>
      <p>Интенсив Т-Банка. Как превратить трекер цены из инструмента поиска самого дешёвого билета в инструмент выбора самой выгодной поездки.</p>
      <p>
        <img src="https://img.shields.io/badge/PRD-FFDD2D?style=flat-square&labelColor=222222" alt="PRD">
        <img src="https://img.shields.io/badge/OpenAPI-6BA539?style=flat-square&logo=openapiinitiative&logoColor=white" alt="OpenAPI">
        <img src="https://img.shields.io/badge/A%2FB%20test-222222?style=flat-square" alt="A/B test">
        <img src="https://img.shields.io/badge/R-276DC3?style=flat-square&logo=r&logoColor=white" alt="R">
      </p>
      <p><b>Результат на данных:</b> Т-Премиум это 36% аудитории, средний чек выше на 48%, заказов на пользователя 7,53 против 4,38. Интенсив пройден, есть диплом выпускника.</p>
    </td>
  </tr>
</table>

<table>
  <tr>
    <td width="46%">
      <a href="./ml/telco-churn-prediction">
        <img src="ml/telco-churn-prediction/assets/banner.svg?v=12" alt="Telco Churn" width="100%">
      </a>
    </td>
    <td>
      <h3><a href="./ml/telco-churn-prediction">Telco Churn: прогноз оттока клиентов</a></h3>
      <p>Полный цикл ML-проекта: пайплайн на scikit-learn, CLI для обучения и скоринга, SHAP, тесты и CI.</p>
      <p>
        <img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
        <img src="https://img.shields.io/badge/scikit--learn-F7931E?style=flat-square&logo=scikit-learn&logoColor=white" alt="scikit-learn">
        <img src="https://img.shields.io/badge/SHAP-0B7285?style=flat-square" alt="SHAP">
      </p>
      <p><b>Результат на тесте:</b> находит 81% уходящих клиентов, из всех предупреждений верные 54%. Главный фактор оттока: помесячный контракт.</p>
    </td>
  </tr>
</table>

<table>
  <tr>
    <td width="46%">
      <a href="./data-analysis/resident-evil-network">
        <img src="data-analysis/resident-evil-network/assets/banner.svg?v=14" alt="Resident Evil Character Network" width="100%">
      </a>
    </td>
    <td>
      <h3><a href="./data-analysis/resident-evil-network">Сеть персонажей Resident Evil: как распадается вселенная</a></h3>
      <p>Сетевой анализ на R: 12 кумулятивных снимков франшизы, сообщества Louvain, центральности. Командный проект, моя часть: подготовка данных и построение сети.</p>
      <p>
        <img src="https://img.shields.io/badge/R-276DC3?style=flat-square&logo=r&logoColor=white" alt="R">
        <img src="https://img.shields.io/badge/igraph-1F77B4?style=flat-square" alt="igraph">
        <img src="https://img.shields.io/badge/visNetwork-E4572E?style=flat-square" alt="visNetwork">
      </p>
      <p><b>Результат:</b> сеть растёт с 5 до 51 персонажа, плотность падает с 0,70 до 0,11, сообществ становится 5. Главный хаб: Chris Redfield.</p>
    </td>
  </tr>
</table>

<table>
  <tr>
    <td width="46%">
      <a href="./data-analysis/kion-user-behavior">
        <img src="data-analysis/kion-user-behavior/assets/banner.svg?v=1" alt="Поведение пользователей онлайн-кинотеатра KION" width="100%">
      </a>
    </td>
    <td>
      <h3><a href="./data-analysis/kion-user-behavior">Кто и как смотрит KION</a></h3>
      <p>Проверка пяти гипотез о поведении зрителей онлайн-кинотеатра на Python: Краскел-Уоллис, Манн-Уитни, Спирмен, хи-квадрат и размеры эффектов к каждому тесту. Переписан с R. Командный проект, моя часть: вопросы о доходе и о выборе между фильмами и сериалами.</p>
      <p>
        <img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
        <img src="https://img.shields.io/badge/pandas-150458?style=flat-square&logo=pandas&logoColor=white" alt="pandas">
        <img src="https://img.shields.io/badge/SciPy-8CAAE6?style=flat-square&logo=scipy&logoColor=white" alt="SciPy">
        <img src="https://img.shields.io/badge/pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white" alt="pytest">
      </p>
      <p><b>Результат:</b> четыре из пяти связей значимы, но ни одна не дотягивает до «малого» эффекта; длительность определяет тип контента, а не демография.</p>
    </td>
  </tr>
</table>

<table>
  <tr>
    <td width="46%">
      <a href="./data-analysis/sephora-reviews-text-mining">
        <img src="data-analysis/sephora-reviews-text-mining/assets/banner.svg?v=4" alt="Ингредиенты косметики и жалобы в отзывах Sephora" width="100%">
      </a>
    </td>
    <td>
      <h3><a href="./data-analysis/sephora-reviews-text-mining">Ингредиенты косметики и жалобы на кожу</a></h3>
      <p>Текст-майнинг 850 тысяч отзывов Sephora на Python: log-ratio, словарь реакции кожи, сравнение продуктов по ингредиентам (Манн-Уитни, поправка Бенджамини-Хохберга), PMI. Переписан с R с исправлением методики. Командный проект.</p>
      <p>
        <img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
        <img src="https://img.shields.io/badge/pandas-150458?style=flat-square&logo=pandas&logoColor=white" alt="pandas">
        <img src="https://img.shields.io/badge/NLP-6E4FB3?style=flat-square" alt="NLP">
        <img src="https://img.shields.io/badge/pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white" alt="pytest">
      </p>
      <p><b>Результат:</b> старый словарь помечал жалобой 44% пятизвёздочных отзывов; после честного сравнения из 285 ингредиентов значимы 7 с небольшими эффектами, глицерина и спирта среди них нет.</p>
    </td>
  </tr>
</table>

<table>
  <tr>
    <td width="46%">
      <a href="./ml/arima-gdp-forecasting">
        <img src="ml/arima-gdp-forecasting/assets/banner.svg?v=12" alt="ARIMA vs SARIMAX" width="100%">
      </a>
    </td>
    <td>
      <h3><a href="./ml/arima-gdp-forecasting">Семейство ARIMA: прогноз ВВП США на sktime</a></h3>
      <p>Экзаменационный проект ИТМО: сравнение 7 моделей временных рядов, пакет с CLI, тестами и CI.</p>
      <p>
        <img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
        <img src="https://img.shields.io/badge/sktime-0F6FC6?style=flat-square" alt="sktime">
        <img src="https://img.shields.io/badge/statsmodels-4A6FA5?style=flat-square" alt="statsmodels">
      </p>
      <p><b>Результат:</b> SARIMAX даёт RMSE 1,13 против 2,45 у наивного прогноза; в README разобраны ограничения данных.</p>
    </td>
  </tr>
</table>

<table>
  <tr>
    <td width="46%">
      <a href="./data-engineering/spark-etl-star-schema">
        <img src="data-engineering/spark-etl-star-schema/assets/banner.svg?v=12" alt="Spark ETL: звездообразная схема в PostgreSQL, витрины в ClickHouse и MongoDB" width="100%">
      </a>
    </td>
    <td>
      <h3><a href="./data-engineering/spark-etl-star-schema">Spark ETL: звездообразная схема в PostgreSQL, витрины в ClickHouse и MongoDB</a></h3>
      <p>Spark читает плоскую выгрузку, строит измерения и факты в PostgreSQL, считает 6 витрин и пишет их в ClickHouse и MongoDB. Docker Compose с healthcheck, секреты в .env, тесты на синтетических данных.</p>
      <p>
        <img src="https://img.shields.io/badge/Spark-E25A1C?style=flat-square&logo=apachespark&logoColor=white" alt="Spark">
        <img src="https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white" alt="PostgreSQL">
        <img src="https://img.shields.io/badge/ClickHouse-FFCC01?style=flat-square" alt="ClickHouse">
        <img src="https://img.shields.io/badge/MongoDB-47A248?style=flat-square&logo=mongodb&logoColor=white" alt="MongoDB">
        <img src="https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white" alt="Docker">
      </p>
    </td>
  </tr>
</table>

<table>
  <tr>
    <td width="46%">
      <a href="./data-engineering/postgresql-article-search">
        <img src="data-engineering/postgresql-article-search/assets/banner.svg?v=12" alt="Article Search: полнотекстовый поиск, рейтинги и подписки на PostgreSQL" width="100%">
      </a>
    </td>
    <td>
      <h3><a href="./data-engineering/postgresql-article-search">Article Search: база данных сервиса поиска статей</a></h3>
      <p>Прикладная схема на PostgreSQL: полнотекстовый поиск на русском (GIN, 1,6 мс против 37 мс на 100 000 статей), цепочка триггеров для рейтингов, бизнес-правила в ограничениях, представления и оконные функции. Тесты на ASSERT и CI на живой базе.</p>
      <p>
        <img src="https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white" alt="PostgreSQL">
        <img src="https://img.shields.io/badge/Full--text_search-F4A261?style=flat-square" alt="Full-text search">
        <img src="https://img.shields.io/badge/PL%2FpgSQL-336791?style=flat-square" alt="PL/pgSQL">
      </p>
    </td>
  </tr>
</table>

<table>
  <tr>
    <td width="46%">
      <a href="./java/flat-collection-manager">
        <img src="java/flat-collection-manager/assets/banner.svg?v=12" alt="Flat Manager: клиент-серверное приложение на Java с авторизацией, многопоточностью и PostgreSQL" width="100%">
      </a>
    </td>
    <td>
      <h3><a href="./java/flat-collection-manager">Flat Manager: клиент-серверное приложение на Java</a></h3>
      <p>Клиент на NIO, сервер с пулами потоков, PostgreSQL через JDBC, регистрация и права владельца на элементы. Хранилище подставляется, поэтому логика тестируется без базы: 58 тестов, в том числе обмен по настоящему сокету. Явно перечислено, что в учебной реализации слабее продакшена (SHA-1, TCP без TLS).</p>
      <p>
        <img src="https://img.shields.io/badge/Java_21-E76F00?style=flat-square&logo=openjdk&logoColor=white" alt="Java">
        <img src="https://img.shields.io/badge/Gradle-02303A?style=flat-square&logo=gradle&logoColor=white" alt="Gradle">
        <img src="https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white" alt="PostgreSQL">
        <img src="https://img.shields.io/badge/JUnit-25A162?style=flat-square&logo=junit5&logoColor=white" alt="JUnit">
      </p>
    </td>
  </tr>
</table>

<table>
  <tr>
    <td width="46%">
      <a href="./java/web-area-checker">
        <img src="java/web-area-checker/assets/banner.svg?v=1" alt="Area Checker: одна задача проверки точки в области на двух веб-стеках" width="100%">
      </a>
    </td>
    <td>
      <h3><a href="./java/web-area-checker">Area Checker: одна задача на двух веб-стеках</a></h3>
      <p>Проверка попадания точки в область с графиком и историей: версия на сервлетах и JSP и версия на JSF, PrimeFaces, CDI и PostgreSQL. Общее ядро без зависимостей с тестами на границах фигур, конфигурация через переменные окружения, CI собирает оба WAR-файла на живой базе.</p>
      <p>
        <img src="https://img.shields.io/badge/Java_17-E76F00?style=flat-square&logo=openjdk&logoColor=white" alt="Java">
        <img src="https://img.shields.io/badge/Jakarta_EE-6C5CE7?style=flat-square&logo=jakartaee&logoColor=white" alt="Jakarta EE">
        <img src="https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white" alt="PostgreSQL">
        <img src="https://img.shields.io/badge/Gradle-02303A?style=flat-square&logo=gradle&logoColor=white" alt="Gradle">
      </p>
    </td>
  </tr>
</table>

<table>
  <tr>
    <td width="46%">
      <a href="./math/complex-plane-fractals">
        <img src="math/complex-plane-fractals/assets/banner.svg?v=1" alt="Complex Plane: фракталы и конформные отображения на NumPy" width="100%">
      </a>
    </td>
    <td>
      <h3><a href="./math/complex-plane-fractals">Complex Plane: фракталы и конформные отображения</a></h3>
      <p>Множества Мандельброта и Жюлиа, бассейны Ньютона и 48 способов раскраски на векторизованном NumPy, плюс конформные отображения области с разрезом по шагам. Доказательства свойств множества, 70 тестов, PDF со всеми раскрасками. Проверка нашла ошибки в исходных формулах отображений, они исправлены и закреплены тестами.</p>
      <p>
        <img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
        <img src="https://img.shields.io/badge/NumPy-013243?style=flat-square&logo=numpy&logoColor=white" alt="NumPy">
        <img src="https://img.shields.io/badge/Matplotlib-11557C?style=flat-square" alt="Matplotlib">
        <img src="https://img.shields.io/badge/pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white" alt="pytest">
      </p>
    </td>
  </tr>
</table>

<table>
  <tr>
    <td width="46%">
      <a href="./data-engineering/web-scraping-goat-breeds">
        <img src="data-engineering/web-scraping-goat-breeds/assets/banner.svg?v=12" alt="Веб-скрейпинг: породы коз" width="100%">
      </a>
    </td>
    <td>
      <h3><a href="./data-engineering/web-scraping-goat-breeds">Веб-скрейпинг: породы коз</a></h3>
      <p>Парсер таблицы пород: retry-сессия, поиск столбцов по заголовкам, абсолютные ссылки, загрузка изображений и HTML-галерея. Тесты на фикстуре, CLI.</p>
      <p>
        <img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
        <img src="https://img.shields.io/badge/BeautifulSoup-4B8BBE?style=flat-square" alt="BeautifulSoup">
        <img src="https://img.shields.io/badge/requests-2C5BB4?style=flat-square" alt="requests">
      </p>
    </td>
  </tr>
</table>

<table>
  <tr>
    <td width="46%">
      <a href="./data-engineering/postgresql-cave-schema">
        <img src="data-engineering/postgresql-cave-schema/assets/banner.svg?v=12" alt="Cave Schema: проектирование базы данных на PostgreSQL" width="100%">
      </a>
    </td>
    <td>
      <h3><a href="./data-engineering/postgresql-cave-schema">Cave Schema: проектирование базы данных на PostgreSQL</a></h3>
      <p>От текста до работающей схемы: инфологическая и даталогическая модели, ограничения целостности, нормализация до BCNF, триггер на PL/pgSQL с тестами и разбор планов запросов с индексами (10,5 мс до 1,1 мс). CI проверяет схему на живом PostgreSQL.</p>
      <p>
        <img src="https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white" alt="PostgreSQL">
        <img src="https://img.shields.io/badge/PL%2FpgSQL-336791?style=flat-square" alt="PL/pgSQL">
        <img src="https://img.shields.io/badge/Mermaid-FF3670?style=flat-square&logo=mermaid&logoColor=white" alt="Mermaid">
      </p>
    </td>
  </tr>
</table>

<table>
  <tr>
    <td width="46%">
      <a href="./data-analysis/movies-cleaning-clustering">
        <img src="data-analysis/movies-cleaning-clustering/assets/banner.svg?v=12" alt="Фильмы: очистка на R и сравнение алгоритмов кластеризации" width="100%">
      </a>
    </td>
    <td>
      <h3><a href="./data-analysis/movies-cleaning-clustering">Фильмы: очистка на R и сравнение алгоритмов кластеризации</a></h3>
      <p>Очистка на R, затем K-Means, MiniBatch, GMM и Ward с метриками качества, PCA и профилями кластеров. Вывод честный: структура в данных слабая, и это показано цифрами.</p>
      <p>
        <img src="https://img.shields.io/badge/R-276DC3?style=flat-square&logo=r&logoColor=white" alt="R">
        <img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
        <img src="https://img.shields.io/badge/scikit--learn-F7931E?style=flat-square&logo=scikit-learn&logoColor=white" alt="scikit--learn">
      </p>
    </td>
  </tr>
</table>

<table>
  <tr>
    <td width="46%">
      <a href="./ml/health-insurance-rate-modeling">
        <img src="ml/health-insurance-rate-modeling/assets/banner.svg?v=13" alt="Тарифы медстрахования: классификация и регрессия без утечки" width="100%">
      </a>
    </td>
    <td>
      <h3><a href="./ml/health-insurance-rate-modeling">Тарифы медстрахования: классификация и регрессия без утечки</a></h3>
      <p>Разбор и исправление лабораторной с утечкой цели: разбиение по планам, пороги классов по train, baseline и ансамбль LR + RF. Тесты показывают, как выглядит утечка.</p>
      <p>
        <img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
        <img src="https://img.shields.io/badge/scikit--learn-F7931E?style=flat-square&logo=scikit-learn&logoColor=white" alt="scikit--learn">
      </p>
    </td>
  </tr>
</table>

| Раздел | О чем |
|---|---|
| [tbank-intensive](./tbank-intensive) | Бизнес-продуктовая и системная аналитика: анализ данных, CustDev, PRD, API, A/B-тест |
| [data-analysis](./data-analysis) | Исследование данных, статистические тесты, сетевой анализ, текст-майнинг |
| [data-engineering](./data-engineering) | ETL на Spark, проектирование БД на PostgreSQL, ClickHouse, MongoDB, веб-скрейпинг |
| [java](./java) | Клиент-серверное приложение и веб-приложение на двух стеках: сеть, многопоточность, JDBC, сервлеты, JSF, тесты |
| [math](./math) | Комплексный анализ в коде: фракталы, бассейны Ньютона, конформные отображения |
| [ml](./ml) | Классификация, временные ряды, оценка и интерпретация моделей |

## Инструменты

<img src="assets/tools.svg?v=15" alt="Инструменты: Python, pandas, NumPy, SciPy, Matplotlib, Jupyter, NLP, log-odds, PMI, Mann-Whitney, chi-square, BeautifulSoup, R, dplyr, ggplot2, igraph, scikit-learn, sktime, statsmodels, SHAP, Apache Spark, PostgreSQL, PL/pgSQL, ClickHouse, MongoDB, Docker, Java, Gradle, JDBC, Servlets, JSF, PrimeFaces, CDI, pytest, JUnit, GitHub Actions, A/B-тесты, PRD, CustDev, OpenAPI, Git" width="100%">

## Структура

```text
projects/
├── tbank-intensive/     # проект с интенсива Т-Банка
├── data-engineering/    # ETL и сбор данных
│   ├── spark-etl-star-schema/
│   ├── postgresql-cave-schema/
│   ├── postgresql-article-search/
│   └── web-scraping-goat-breeds/
├── java/                # приложения на Java
│   ├── flat-collection-manager/
│   └── web-area-checker/
├── math/                # математика в коде
│   └── complex-plane-fractals/
├── data-analysis/       # анализ данных
│   ├── resident-evil-network/
│   ├── sephora-reviews-text-mining/
│   ├── kion-user-behavior/
│   └── movies-cleaning-clustering/
├── ml/                  # машинное обучение
│   ├── telco-churn-prediction/
│   ├── arima-gdp-forecasting/
│   └── health-insurance-rate-modeling/
├── _template/           # шаблон для нового проекта
└── README.md
```

## Связаться

Лучше всего писать в [Telegram](https://t.me/ollogi). Резюме лежит [здесь](https://drive.google.com/drive/folders/1k8JxVXoA4IyDKNency-2qoXDov1iHgMl).
