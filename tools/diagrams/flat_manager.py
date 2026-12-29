"""Схемы для java/flat-collection-manager: ER базы и модель классов."""
from pathlib import Path

from svgkit import Canvas, Col, Scene, Table, Theme, end_mark, header, legend, link, ortho, route, text_width

OUT = Path(__file__).resolve().parents[2] / "java/flat-collection-manager/docs"
T = Theme(head="#a3125a", head2="#d6377f", accent="#c21f6e", pk="#e0902a", fk="#1f93a8", ink="#2a0a22",
          muted="#775468", stripe="#fdf1f6", chip="#fbdce9",
          scene=Scene(bg=("#1c0617", "#a3125a"), glows=[(0, .6, .3, "#ff4a1c", .55), (.55, 0, .3, "#ffd166", .4),
                                                           (1, .9, .35, "#ff5fa2", .5)], accent="#ff5fa2",
                      ink="#2a0a22"))
BG = "#fff4f8"
T_PROTO = Theme(head="#33307a", head2="#4f4ab0", accent=T.accent, ink=T.ink, muted=T.muted, stripe="#f5f6fa",
                border="#e2e4ee", chip="#eceef6")
T_ENUM = Theme(head="#0f7f8c", head2="#1896a5", accent=T.accent, ink=T.ink, muted=T.muted, stripe="#f2f8f8",
               border="#dcebea", chip="#e6f2f1")


def er() -> None:
    cv = Canvas(1200, 700, BG)
    header(cv, "Схема базы данных", "PostgreSQL: пользователи и их квартиры, владелец задаётся внешним ключом", T,
           "SQL!")
    users = Table("users", [Col("login", "varchar(32)", "PK", "^[A-Za-z0-9_.-]{3,32}$"),
                            Col("salt", "varchar(64)"), Col("password_hash", "varchar(128)", note="SHA-1 + соль"),
                            Col("created_at", "timestamptz", note="default now()")], 64, 150, T)
    flats = Table("flats", [Col("id", "bigint", "PK", "flat_id_seq"), Col("name", "text", note="не пустое"),
                            Col("coord_x", "bigint"), Col("coord_y", "real", note="> -519"),
                            Col("creation_date", "timestamptz", note="default now()"),
                            Col("area", "integer", note="null | > 0"), Col("number_of_rooms", "integer", note="> 0"),
                            Col("height", "integer", note="> 0"), Col("kitchen_area", "real", note="> 0"),
                            Col("view", "varchar(8)", note="STREET · YARD · BAD · GOOD"),
                            Col("house_name", "text"), Col("house_year", "integer", note="> 0"),
                            Col("house_flats_on_floor", "bigint", note="> 0"), Col("house_lifts", "bigint", note="> 0"),
                            Col("owner", "varchar(32)", "FK", "индекс flats_owner_idx")], 0, 120, T)
    flats.x = users.x + users.w + 150
    link(cv, users, "login", flats, "owner", "one", "zero_many", T.accent, "r", "l", label="владеет")
    users.draw(cv)
    flats.draw(cv)
    # группы полей встроенных объектов
    for first, last, name in (("coord_x", "coord_y", "Coordinates"), ("house_name", "house_lifts", "House")):
        i0 = [c.name for c in flats.cols].index(first)
        i1 = [c.name for c in flats.cols].index(last)
        y0, y1 = flats.row_y(i0) - 13.5, flats.row_y(i1) + 13.5
        x = flats.x + flats.w + 14
        cv.add(f'<path d="M{x} {y0 + 2}h6v{y1 - y0 - 4}h-6" stroke="{T.head2}" stroke-width="1.6" fill="none" '
               f'stroke-linecap="round"/>')
        cv.text(x + 14, (y0 + y1) / 2 + 4.5, name, 12, 500, T.head2)
    cv.width = flats.x + flats.w + 140
    cv.height = flats.y + flats.h + 112
    legend(cv, 64, cv.height - 46, T, BG)
    cv.save(OUT / "er.svg", "Схема базы данных: users и flats")


def uml_end(cv: Canvas, p, side: str, kind: str, color: str) -> None:
    x, y = p
    s = -1 if side == "l" else 1
    if kind == "composition":
        cv.add(f'<path d="M{x} {y}l{8 * s} -5.5l{8 * s} 5.5l{-8 * s} 5.5z" fill="{color}"/>')
    elif kind == "arrow":
        cv.add(f'<path d="M{x + 9 * s} {y - 5}L{x} {y}L{x + 9 * s} {y + 5}" stroke="{color}" stroke-width="1.8" '
               f'fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


def assoc(cv: Canvas, a: Table, acol, b: Table, bcol, color: str, mid=None, start="composition", dashed=False,
          label="") -> None:
    sa, sb = ("r", "l") if a.x + a.w <= b.x else ("l", "r")
    pa, pb = a.anchor(acol, sa), b.anchor(bcol, sb)
    pts = route(pa, sa, pb, sb, mid)
    dash = ' stroke-dasharray="6 5"' if dashed else ""
    cv.parts.insert(0, f'<path d="{ortho(pts)}" stroke="{color}" stroke-width="1.7" fill="none"{dash}/>')
    uml_end(cv, pa, sa, start, color)
    uml_end(cv, pb, sb, "arrow", color)
    if label:
        lx = (pts[0][0] + pts[1][0]) / 2 if len(pts) == 2 else (pts[0][0] + pts[1][0]) / 2
        lw = text_width(label, 10.5) + 14
        cv.add(f'<rect x="{lx - lw / 2:.1f}" y="{pts[0][1] - 22:.1f}" width="{lw:.1f}" height="17" rx="8.5" '
               f'fill="{BG}" stroke="{color}" stroke-opacity=".35"/>')
        cv.text(lx, pts[0][1] - 10, label, 10.5, 500, color, anchor="middle")


def model() -> None:
    cv = Canvas(1600, 1000, BG)
    header(cv, "Модель классов", "Общий модуль common: протокол клиент-сервер и предметная область", T,
           "UML!")
    rec = lambda n, cols, x, y, th=T, st="record": Table(n, [Col(a, b) for a, b in cols], x, y, th, kind="class",
                                                          stereotype=st)
    enum = lambda n, vals, x, y: Table(n, [Col(v) for v in vals], x, y, T_ENUM, kind="class", stereotype="enum")
    cmd = enum("CommandType", ["HELP · EXIT", "REGISTER · LOGIN", "INFO · SHOW", "ADD · UPDATE", "ADD_IF_MIN",
                               "REMOVE_BY_ID · CLEAR", "REMOVE_GREATER", "REMOVE_LOWER", "SUM_OF_HEIGHT",
                               "GROUP_COUNTING_BY_HOUSE", "FILTER_STARTS_WITH_NAME", "EXECUTE_SCRIPT"], 64, 130)
    status = enum("Status", ["OK", "ERROR", "AUTH_REQUIRED", "FORBIDDEN", "NOT_FOUND"], 64, 0)
    status.y = cmd.y + cmd.h + 50
    gx = max(cmd.w, status.w) + 64 + 110
    req = rec("Request", [("login", "String"), ("password", "String"), ("type", "CommandType"), ("argument", "String"),
                          ("element", "FlatDraft")], gx, 130, T_PROTO)
    resp = rec("Response", [("status", "Status"), ("message", "String"), ("flats", "List<Flat>")], gx, 0, T_PROTO)
    resp.y = status.y + 20
    mx = max(req.x + req.w, resp.x + resp.w) + 130
    draft = rec("FlatDraft", [("name", "String"), ("coordinates", "Coordinates"), ("area", "Integer"),
                              ("numberOfRooms", "int"), ("height", "int"), ("kitchenArea", "Float"), ("view", "View"),
                              ("house", "House")], mx, 130)
    flat = rec("Flat", [("id", "long"), ("name", "String"), ("coordinates", "Coordinates"),
                        ("creationDate", "ZonedDateTime"), ("area", "Integer"), ("numberOfRooms", "int"),
                        ("height", "int"), ("kitchenArea", "Float"), ("view", "View"), ("house", "House"),
                        ("owner", "String")], mx, 0)
    flat.y = draft.y + draft.h + 90
    w = max(draft.w, flat.w)
    draft.w = flat.w = w
    vx = mx + w + 150
    coords = rec("Coordinates", [("x", "Long"), ("y", "Float")], vx, 130)
    house = rec("House", [("name", "String"), ("year", "Integer"), ("numberOfFlatsOnFloor", "Long"),
                          ("numberOfLifts", "long")], vx, coords.y + coords.h + 50)
    view = enum("View", ["STREET", "YARD", "BAD", "GOOD"], vx, house.y + house.h + 50)
    c = T.accent
    assoc(cv, req, "type", cmd, None, T_ENUM.head2, start="none")
    assoc(cv, resp, "status", status, None, T_ENUM.head2, start="none")
    assoc(cv, req, "element", draft, None, c, start="composition")
    assoc(cv, resp, "flats", flat, None, c, start="composition", label="0..*")
    for owner, lane in ((draft, vx - 70), (flat, vx - 70)):
        assoc(cv, owner, "coordinates", coords, None, c, mid=lane - 40)
        assoc(cv, owner, "house", house, None, c, mid=lane)
        assoc(cv, owner, "view", view, None, T_ENUM.head2, mid=lane + 40, start="none")
    # Flat -> FlatDraft: toDraft() / withDraft()
    ax = draft.x + 46
    cv.parts.insert(0, f'<path d="M{ax} {flat.y}V{draft.y + draft.h}" stroke="{c}" stroke-width="1.7" '
                       f'stroke-dasharray="6 5" fill="none"/>')
    uml_end(cv, (ax, draft.y + draft.h), "t", "none", c)
    cv.add(f'<path d="M{ax - 5} {draft.y + draft.h + 9}L{ax} {draft.y + draft.h}L{ax + 5} {draft.y + draft.h + 9}" '
           f'stroke="{c}" stroke-width="1.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    lab = "toDraft() · withDraft()"
    lw = text_width(lab, 10.5) + 14
    ly = (flat.y + draft.y + draft.h) / 2
    cv.add(f'<rect x="{ax + 12}" y="{ly - 9}" width="{lw:.1f}" height="18" rx="9" fill="{BG}" stroke="{c}" '
           f'stroke-opacity=".35"/>')
    cv.text(ax + 12 + lw / 2, ly + 4, lab, 10.5, 500, c, anchor="middle")
    nodes = [cmd, status, req, resp, draft, flat, coords, house, view]
    for n in nodes:
        n.draw(cv)
    cv.width = max(n.x + n.w for n in nodes) + 70
    cv.height = max(n.y + n.h for n in nodes) + 112
    # легенда
    y, x = cv.height - 46, 64
    for th, lab in ((T_PROTO, "протокол"), (T, "предметная область"), (T_ENUM, "перечисление")):
        cv.add(f'<rect x="{x}" y="{y - 13}" width="26" height="16" rx="4" fill="{th.head}"/>')
        cv.text(x + 34, y, lab, 11.5, 500, T.muted)
        x += 34 + text_width(lab, 11.5, weight=500) + 26
    cv.add(f'<path d="M{x} {y - 4.5}h40" stroke="{c}" stroke-width="1.7"/>')
    uml_end(cv, (x, y - 4.5), "r", "composition", c)
    uml_end(cv, (x + 40, y - 4.5), "l", "arrow", c)
    cv.text(x + 48, y, "композиция", 11.5, 500, T.muted)
    x += 48 + text_width("композиция", 11.5, weight=500) + 26
    cv.add(f'<path d="M{x} {y - 4.5}h40" stroke="{c}" stroke-width="1.7" stroke-dasharray="6 5"/>')
    cv.text(x + 48, y, "преобразование", 11.5, 500, T.muted)
    cv.save(OUT / "model.svg", "Модель классов модуля common")


if __name__ == "__main__":
    er()
    model()
