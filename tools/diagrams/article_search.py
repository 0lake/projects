"""Схемы для data-engineering/postgresql-article-search."""
from pathlib import Path

from svgkit import Canvas, Col, Scene, Table, Theme, header, legend, link

OUT = Path(__file__).resolve().parents[2] / "data-engineering/postgresql-article-search/docs"
T = Theme(head="#8a4b1c", head2="#c27a35", accent="#2f6bd0", pk="#e0902a", fk="#2f6bd0", ink="#2a1608",
          muted="#705a45", stripe="#fbf2e2", chip="#f6e2bd",
          scene=Scene(bg=("#160c04", "#6d4617"), glows=[(0, .5, .3, "#c23a14", .6), (.5, 0, .3, "#4f7fe0", .55),
                                                           (1, .1, .35, "#e8c872", .45)], accent="#e8a93a",
                      ink="#2a1608"))
BG = "#fdf3e0"


def er() -> None:
    cv = Canvas(1640, 1016, BG)
    header(cv, "Даталогическая модель", "10 таблиц PostgreSQL: пользователи, статьи, авторство, теги и активность", T,
           "SQL!")
    user = Table("app_user", [
        Col("user_id", "serial", "PK"), Col("nickname", "varchar(30)", note="unique"),
        Col("email", "varchar(254)", note="unique, regex"), Col("phone_number", "varchar(16)", note="E.164"),
        Col("password_hash", "varchar(255)"), Col("age", "integer", note="18..120"),
        Col("status", "user_status"), Col("role", "user_role"), Col("created_at", "timestamptz")], 64, 120, T)
    sub = Table("subscription", [
        Col("subscription_id", "serial", "PK"), Col("user_id", "integer", "FK", "unique"),
        Col("plan", "subscription_plan"), Col("price", "integer", note="≥ 0"), Col("terms", "varchar(100)"),
        Col("status", "subscription_status"), Col("updated_at", "timestamptz")], 64, 470, T)
    sq = Table("search_query", [
        Col("search_id", "serial", "PK"), Col("user_id", "integer", "FK"), Col("query_text", "varchar(200)"),
        Col("searched_at", "timestamptz")], 64, 770, T)
    review = Table("review", [
        Col("review_id", "serial", "PK"), Col("user_id", "integer", "FK"), Col("article_id", "integer", "FK"),
        Col("rating", "smallint", note="1..5"), Col("content", "varchar(400)"), Col("review_date", "date")],
        548, 120, T)
    fav = Table("favorite", [
        Col("user_id", "integer", "PK FK"), Col("article_id", "integer", "PK FK"), Col("added_at", "timestamptz")],
        548, 380, T)
    author = Table("author", [
        Col("author_id", "serial", "PK"), Col("name", "varchar(50)"), Col("description", "varchar(500)"),
        Col("user_id", "integer", "FK", "unique, null"), Col("nationality", "char(2)", note="ISO 3166"),
        Col("total_articles", "integer", note="триггер"), Col("rating", "numeric(3,2)", note="триггер"),
        Col("scopus_id", "varchar(11)", note="unique")], 548, 560, T)
    art = Table("article", [
        Col("article_id", "serial", "PK"), Col("title", "varchar(200)"), Col("content", "text"),
        Col("publication_date", "date"), Col("size", "integer", note="generated"), Col("views", "integer", note="≥ 0"),
        Col("status", "article_status"), Col("category", "article_category"),
        Col("scopus_id", "varchar(11)", note="unique"), Col("rating", "numeric(3,2)", note="триггер"),
        Col("search_vector", "tsvector", note="GIN")], 960, 120, T)
    aa_y = author.row_y(0) - 4 - 13.5 - 42
    aa = Table("article_author", [Col("author_id", "integer", "PK FK"), Col("article_id", "integer", "PK FK")],
               art.x + art.w + 96, aa_y, T)
    at = Table("article_tag", [Col("article_id", "integer", "PK FK"), Col("tag_id", "integer", "PK FK")],
               art.x + art.w + 96, 120, T)
    tag = Table("tag", [Col("tag_id", "serial", "PK"), Col("name", "varchar(20)", note="unique"),
                        Col("colour", "varchar(7)", note="#RRGGBB"), Col("description", "varchar(100)")],
                art.x + art.w + 96, 300, T)
    tables = [user, sub, sq, review, fav, author, art, aa, at, tag]
    c = T.accent
    link(cv, user, "user_id", sub, "user_id", "one", "zero_one", c, "l", "l", mid=34)
    link(cv, user, "user_id", sq, "user_id", "one", "zero_many", c, "l", "l", mid=34)
    link(cv, user, "user_id", review, "user_id", "one", "zero_many", c, "r", "l", mid=490)
    link(cv, user, "user_id", fav, "user_id", "one", "zero_many", c, "r", "l", mid=490)
    link(cv, user, None, author, "user_id", "zero_one", "zero_one", c, "r", "l", mid=515)
    link(cv, art, "article_id", review, "article_id", "one", "zero_many", c, "l", "r", mid=918)
    link(cv, art, "article_id", fav, "article_id", "one", "zero_many", c, "l", "r", mid=918)
    link(cv, author, "author_id", aa, "author_id", "one", "zero_many", c, "r", "l")
    link(cv, art, "article_id", aa, "article_id", "one", "zero_many", c, "r", "l", mid=art.x + art.w + 44)
    link(cv, art, "article_id", at, "article_id", "one", "zero_many", c, "r", "l")
    link(cv, tag, "tag_id", at, "tag_id", "one", "zero_many", c, "r", "r", mid=max(tag.x + tag.w, at.x + at.w) + 26)
    for tb in tables:
        tb.draw(cv)
    cv.width = max(tb.x + tb.w for tb in tables) + 70
    legend(cv, 64, 968, T, BG)
    cv.save(OUT / "er.svg", "Даталогическая модель сервиса поиска статей")


def info() -> None:
    from svgkit import Diamond, chip, connect, mid_anchor
    cv = Canvas(1360, 900, BG)
    header(cv, "Инфологическая модель", "Сущности предметной области и связи между ними, без деталей реализации", T,
           "ER!")
    E = lambda name, attrs, x, y: Table(name, [Col(a) for a in attrs], x, y, T, kind="entity", width=170)
    sub = E("Subscription", ["plan", "price", "terms", "status"], 64, 110)
    user = E("User", ["nickname", "email", "phone_number", "age", "status", "role"], 64, 450)
    sq = E("SearchQuery", ["query_text", "searched_at"], 64, 780)
    author = E("Author", ["name", "description", "nationality", "scopus_id", "total_articles", "rating"], 760, 100)
    art = E("Article", ["title", "content", "publication_date", "views", "status", "category", "rating"], 760, 450)
    tag = E("Tag", ["name", "colour", "description"], 1140, 450)
    c = T.accent
    own = Diamond("владеет", user.x + user.w / 2, (sub.y + sub.h + user.y) / 2, T)
    makes = Diamond("делает", user.x + user.w / 2, (user.y + user.h + sq.y) / 2, T)
    review = Diamond("Отзыв", 500, user.y + 75, T, attrs="оценка, текст, дата")
    fav = Diamond("Избранное", 500, user.y + 180, T, attrs="дата добавления")
    is_a = Diamond("является", 500, 372, T)
    writes = Diamond("пишет", art.x + art.w / 2, (author.y + author.h + art.y) / 2, T)
    tagged = Diamond("помечена", (art.x + art.w + tag.x) / 2, tag.y + tag.h / 2, T)
    connect(cv, mid_anchor(sub, "b"), "b", own.anchor("t"), "t", c, "0..1", bg=BG)
    connect(cv, own.anchor("b"), "b", mid_anchor(user, "t"), "t", c, card_b="1", bg=BG)
    connect(cv, mid_anchor(user, "b"), "b", makes.anchor("t"), "t", c, "1", bg=BG)
    connect(cv, makes.anchor("b"), "b", mid_anchor(sq, "t"), "t", c, card_b="N", bg=BG)
    for d in (review, fav):
        connect(cv, (user.x + user.w, d.cy), "r", d.anchor("l"), "l", c, "M", bg=BG)
        connect(cv, d.anchor("r"), "r", (art.x, d.cy), "l", c, card_b="N", bg=BG)
    connect(cv, (user.x + user.w, user.y + 21), "r", is_a.anchor("l"), "l", c, "0..1", mid=360, bg=BG)
    connect(cv, is_a.anchor("r"), "r", (author.x + 34, author.y + author.h), "b", c, card_b="0..1", bg=BG)
    connect(cv, mid_anchor(author, "b"), "b", writes.anchor("t"), "t", c, "M", bg=BG)
    connect(cv, writes.anchor("b"), "b", mid_anchor(art, "t"), "t", c, card_b="N", bg=BG)
    connect(cv, (art.x + art.w, tagged.cy), "r", tagged.anchor("l"), "l", c, "M", bg=BG)
    connect(cv, tagged.anchor("r"), "r", (tag.x, tagged.cy), "l", c, card_b="N", bg=BG)
    for n in (sub, user, sq, author, art, tag):
        n.draw(cv)
    for d in (own, makes, review, fav, is_a, writes, tagged):
        d.draw(cv)
    cv.height = sq.y + sq.h + 102
    y = cv.height - 46
    cv.add(f'<rect x="64" y="{y - 13}" width="26" height="16" rx="4" fill="{T.head}"/>')
    cv.text(98, y, "сущность", 11.5, 500, T.muted)
    cv.add(f'<path d="M192 {y - 13}l15 8l-15 8l-15 -8z" fill="#ffd977" stroke="{T.ink}" stroke-width="1.8"/>')
    cv.text(214, y, "связь (под названием её атрибуты)", 11.5, 500, T.muted)
    chip(cv, 486, y - 4, "M", c, BG)
    cv.text(504, y, "кратность со стороны сущности", 11.5, 500, T.muted)
    cv.save(OUT / "infological.svg", "Инфологическая модель сервиса поиска статей")


if __name__ == "__main__":
    er()
    info()
