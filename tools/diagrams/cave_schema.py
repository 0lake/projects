"""Схемы для data-engineering/postgresql-cave-schema."""
from pathlib import Path

from svgkit import Canvas, Col, Diamond, Scene, Table, Theme, chip, connect, header, legend, link, mid_anchor

OUT = Path(__file__).resolve().parents[2] / "data-engineering/postgresql-cave-schema/docs"
T = Theme(head="#1b5a85", head2="#2f86bb", accent="#2277ab", pk="#e8871e", fk="#1f9e8a", ink="#06192e",
          muted="#4d6377", stripe="#eef7fd", chip="#d8edfa",
          scene=Scene(bg=("#050b1a", "#1b4f73"), glows=[(0, .6, .3, "#ff4a1c", .55), (.55, 0, .3, "#9be8ff", .4),
                                                           (1, .9, .35, "#3aa0e0", .5)], accent="#4db4ea",
                      ink="#06192e", cream="#eaf8ff"))
BG = "#f3fafe"


def er() -> None:
    cv = Canvas(1700, 1000, BG)
    header(cv, "Даталогическая модель", "10 таблиц: 7 сущностей и 3 таблицы связей, все в 3НФ", T,
           "SQL!")
    loc = Table("location", [Col("location_id", "serial", "PK"), Col("name", "varchar(100)", note="unique"),
                             Col("coordinates", "point")], 64, 470, T)
    cre = Table("creature", [Col("creature_id", "serial", "PK"), Col("name", "varchar(100)"),
                             Col("speed", "integer", note="0..300000"), Col("description", "text"),
                             Col("current_location", "integer", "FK"), Col("status", "varchar(30)", note="in (...)")],
                loc.x + loc.w + 96, 120, T)
    pen = Table("penguin", [Col("penguin_id", "serial", "PK"), Col("habitat", "varchar(100)"),
                            Col("population_size", "integer", note="≥ 0"), Col("behaviour", "varchar(100)"),
                            Col("current_location", "integer", "FK"), Col("status", "varchar(30)", note="in (...)")],
                loc.x + loc.w + 96, 372, T)
    hum = Table("human", [Col("human_id", "serial", "PK"), Col("name", "varchar(50)"), Col("age", "integer", note="0..120"),
                          Col("gender", "gender_enum"), Col("emotion", "varchar(100)"),
                          Col("current_location", "integer", "FK"), Col("status", "varchar(30)", note="in (...)")],
                loc.x + loc.w + 96, 624, T)
    right = max(t.x + t.w for t in (cre, pen, hum))
    cx = right + 110
    chase = Table("chase", [Col("creature_id", "integer", "PK FK"), Col("penguin_id", "integer", "PK FK"),
                            Col("human_id", "integer", "PK FK")], cx, 150, T)
    blur = Table("blur", [Col("fog_id", "integer", "PK FK"), Col("penguin_id", "integer", "PK FK"),
                          Col("human_id", "integer", "PK FK")], cx, 420, T)
    exp = Table("explore", [Col("cave_id", "integer", "PK FK"), Col("human_id", "integer", "PK FK")], cx, 720, T)
    fx = max(t.x + t.w for t in (chase, blur, exp)) + 110
    fog = Table("fog", [Col("fog_id", "serial", "PK"), Col("visibility", "integer", note="≥ 0"),
                        Col("density", "integer", note="0..10"), Col("duration_time", "interval")],
                fx, blur.row_y(0) - 4 - 13.5 - 42, T)
    cave = Table("cave", [Col("cave_id", "serial", "PK"), Col("size", "integer", note="≥ 0"),
                          Col("age", "integer", note="≥ 0"), Col("depth", "integer", note="≥ 0")],
                 fx, exp.row_y(0) - 4 - 13.5 - 42, T)
    gal = Table("gallery", [Col("gallery_id", "serial", "PK"), Col("size", "integer", note="≥ 0"),
                            Col("carving_technique", "varchar(100)"), Col("cave_id", "integer", "FK", "unique")],
                fx + 40, cave.y + cave.h + 50, T)
    c = T.accent
    for t in (cre, pen, hum):
        link(cv, loc, "location_id", t, "current_location", "zero_one", "zero_many", c, "r", "l", mid=(loc.x + loc.w + cre.x) / 2)
    link(cv, cre, "creature_id", chase, "creature_id", "one", "zero_many", c, "r", "l", mid=right + 30)
    link(cv, pen, "penguin_id", chase, "penguin_id", "one", "zero_many", c, "r", "l", mid=right + 50)
    link(cv, pen, "penguin_id", blur, "penguin_id", "one", "zero_many", c, "r", "l", mid=right + 50)
    link(cv, hum, "human_id", chase, "human_id", "one", "zero_many", c, "r", "l", mid=right + 70)
    link(cv, hum, "human_id", blur, "human_id", "one", "zero_many", c, "r", "l", mid=right + 70)
    link(cv, hum, "human_id", exp, "human_id", "one", "zero_many", c, "r", "l", mid=right + 70)
    link(cv, fog, "fog_id", blur, "fog_id", "one", "zero_many", c, "l", "r")
    link(cv, cave, "cave_id", exp, "cave_id", "one", "zero_many", c, "l", "r")
    link(cv, cave, "cave_id", gal, "cave_id", "one", "zero_one", c, "r", "r",
         mid=max(cave.x + cave.w, gal.x + gal.w) + 26)
    tables = [loc, cre, pen, hum, chase, blur, exp, fog, cave, gal]
    for t in tables:
        t.draw(cv)
    cv.width = max(t.x + t.w for t in tables) + 80
    cv.height = max(t.y + t.h for t in tables) + 102
    legend(cv, 64, cv.height - 46, T, BG)
    cv.save(OUT / "er.svg", "Даталогическая модель: пещера, туман, пингвины, люди и существо")


def info() -> None:
    cv = Canvas(1500, 900, BG)
    header(cv, "Инфологическая модель", "Сюжет: в тумане у пещеры люди и пингвины прячутся от существа", T,
           "ER!")
    E = lambda name, attrs, x, y, h=None, h2=None: Table(name, [Col(a) for a in attrs], x, y,
                                                         Theme(h or T.head, h2 or T.head2, T.accent, ink=T.ink,
                                                               muted=T.muted, stripe=T.stripe, border=T.border),
                                                         kind="entity", width=170)
    loc = E("Location", ["name", "coordinates"], 64, 430, "#1f6b4f", "#2f9e72")
    cre = E("Creature", ["name", "speed", "description", "status"], 400, 120)
    pen = E("Penguin", ["habitat", "population_size", "behaviour", "status"], 400, 400)
    hum = E("Human", ["name", "age", "gender", "emotion", "status"], 400, 660)
    c = T.accent
    chase = Diamond("Chase", 820, 230, T, attrs="погоня")
    blur = Diamond("Blur", 820, 480, T, attrs="укрытие туманом")
    exp = Diamond("Explore", 820, 760, T, attrs="исследование")
    fog = E("Fog", ["visibility", "density", "duration_time"], 1100, 0)
    fog.y = blur.cy - fog.h / 2
    cave = E("Cave", ["size", "age", "depth"], 1100, 0)
    cave.y = exp.cy - cave.h / 2
    gal = E("Gallery", ["size", "carving_technique"], 1100, cave.y + cave.h + 90)
    for t in (cre, pen, hum):
        connect(cv, mid_anchor(loc, "r"), "r", (t.x, t.y + 21), "l", c, "1", "N", mid=330, bg=BG)
    connect(cv, (cre.x + cre.w, chase.cy), "r", chase.anchor("l"), "l", c, "N", bg=BG)
    connect(cv, (pen.x + pen.w, pen.y + 40), "r", chase.anchor("b"), "b", c, "N", bg=BG)
    connect(cv, (pen.x + pen.w, blur.cy), "r", blur.anchor("l"), "l", c, "N", bg=BG)
    connect(cv, (hum.x + hum.w, hum.y + 40), "r", blur.anchor("b"), "b", c, "N", bg=BG)
    connect(cv, (hum.x + hum.w, exp.cy), "r", exp.anchor("l"), "l", c, "N", bg=BG)
    connect(cv, blur.anchor("r"), "r", (fog.x, blur.cy), "l", c, card_b="N", bg=BG)
    connect(cv, exp.anchor("r"), "r", (cave.x, exp.cy), "l", c, card_b="M", bg=BG)
    connect(cv, mid_anchor(cave, "b"), "b", mid_anchor(gal, "t"), "t", c, "1", "1", bg=BG)
    for n in (loc, cre, pen, hum, fog, cave, gal):
        n.draw(cv)
    for d in (chase, blur, exp):
        d.draw(cv)
    cv.width = 1340
    cv.height = gal.y + gal.h + 102
    y = cv.height - 46
    cv.add(f'<rect x="64" y="{y - 13}" width="26" height="16" rx="4" fill="{T.head}"/>')
    cv.text(98, y, "сущность", 11.5, 500, T.muted)
    cv.add(f'<rect x="170" y="{y - 13}" width="26" height="16" rx="4" fill="#1f6b4f"/>')
    cv.text(204, y, "место", 11.5, 500, T.muted)
    cv.add(f'<path d="M270 {y - 13}l15 8l-15 8l-15 -8z" fill="#ffd977" stroke="{T.ink}" stroke-width="1.8"/>')
    cv.text(292, y, "связь", 11.5, 500, T.muted)
    chip(cv, 360, y - 4, "N", c, BG)
    cv.text(376, y, "кратность со стороны сущности", 11.5, 500, T.muted)
    cv.save(OUT / "infological.svg", "Инфологическая модель: пещера, туман, пингвины, люди и существо")


if __name__ == "__main__":
    er()
    info()
