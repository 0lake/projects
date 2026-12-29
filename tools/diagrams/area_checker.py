"""Схема архитектуры для java/web-area-checker."""
from pathlib import Path

from svgkit import Canvas, Col, Scene, Table, Theme, header, ortho, text_width

OUT = Path(__file__).resolve().parents[2] / "java/web-area-checker/docs"
BG = "#f6f3ff"
INK, MUTED = "#1a1445", "#5f5a85"
VIOLET, MINT, CORAL = "#5b4bdb", "#14a37f", "#f0793a"
SCENE = Scene(bg=("#100d2b", "#4a3fc4"), glows=[(0, .6, .3, "#ff4a1c", .5), (.5, 0, .3, "#5ff0c1", .4),
                                              (1, .9, .35, "#b9a8ff", .45)], accent="#2fd0a0", ink=INK, cream="#efeaff")


def th(h1, h2):
    return Theme(head=h1, head2=h2, accent=h2, ink=INK, muted=MUTED, stripe="#f3f0ff", chip="#e4deff", scene=SCENE)


def box(name, st, rows, x, y, t, w=None):
    return Table(name, [Col(a, note=b) for a, b in rows], x, y, t, kind="module", stereotype=st, width=w)


def arrow(cv, pts, color, label="", dashed=False, lab_pos=None):
    dash = ' stroke-dasharray="6 5"' if dashed else ""
    cv.parts.insert(0, f'<path d="{ortho(pts)}" stroke="{color}" stroke-width="2.6" fill="none"{dash}/>')
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    if x0 == x1:
        s = 1 if y1 > y0 else -1
        cv.add(f'<path d="M{x1 - 6} {y1 - 10 * s}L{x1} {y1}L{x1 + 6} {y1 - 10 * s}z" fill="{color}"/>')
    if label:
        lx, ly = lab_pos
        lw = text_width(label, 11, weight=600) + 16
        cv.add(f'<rect x="{lx - lw / 2:.1f}" y="{ly - 10}" width="{lw:.1f}" height="20" rx="10" fill="#fffdf8" '
               f'stroke="{color}" stroke-width="1.8"/>')
        cv.text(lx, ly + 4, label, 11, 600, color, anchor="middle")


def architecture() -> None:
    cv = Canvas(1180, 760, BG)
    header(cv, "Одно ядро, два веба", "Два веб-модуля на общем ядре: сервлеты с JSP и JSF с базой данных", th(VIOLET, VIOLET),
           "HTTP!")
    browser = box("Браузер", "клиент", [("форма", "ввод X, Y, R"), ("SVG-график", "клик ставит точку")], 0, 120,
                  th("#5a4fcf", "#8a7fe0"), 300)
    servlets = box("servlets-jsp", "Tomcat 10.1", [("ControllerServlet", "маршрутизация"),
                                                   ("AreaCheckServlet", "проверка и ответ"),
                                                   ("ResultStore", "история в сессии"),
                                                   ("index.jsp · result.jsp", "JSTL, c:out")], 64, 330,
                   th("#4d3fc4", "#7b6cf0"), 470)
    jsf = box("jsf-app", "WildFly", [("AreaBean", "SessionScoped, CDI"), ("PointRepository", "JDBC"),
                                     ("main.xhtml", "PrimeFaces, SVG-график"), ("schema.sql", "при первом запуске")],
              0, 330, th("#2e2a8f", "#5546d6"), 470)
    jsf.x = servlets.x + servlets.w + 80
    browser.x = (servlets.x + jsf.x + jsf.w) / 2 - browser.w / 2
    core = box("core", "чистая Java 17, без зависимостей",
               [("Checker", "разбор строк, диапазоны, расчёт попадания"),
                ("Region", "CircleTriangleSquare, RectTriangleCircle"),
                ("Range · Radius", "CheckInput, CheckResult"), ("InvalidInputException", "JUnit-тесты границ")],
               64, 600, th("#0d7a5f", MINT), 0)
    core.w = jsf.x - 80 + 220 - 64
    pg = box("PostgreSQL", "база данных", [("points", "точки по сессиям")], 0, 600, th("#1f5fae", "#3184d6"))
    pg.x = jsf.x + jsf.w - pg.w
    core.w = pg.x - 70 - core.x
    c1, c2 = "#5b4bdb", "#33289c"
    bx, by = browser.x + browser.w / 2, browser.y + browser.h
    sx, jx = servlets.x + servlets.w / 2, jsf.x + jsf.w / 2
    mid = (by + servlets.y) / 2
    arrow(cv, [(bx - 40, by), (bx - 40, mid), (sx, mid), (sx, servlets.y)], c1, "HTTP", lab_pos=((bx - 40 + sx) / 2, mid))
    arrow(cv, [(bx + 40, by), (bx + 40, mid), (jx, mid), (jx, jsf.y)], c2, "HTTP + AJAX",
          lab_pos=((bx + 40 + jx) / 2, mid))
    sb, jb = servlets.y + servlets.h, jsf.y + jsf.h
    mid2 = (sb + core.y) / 2
    arrow(cv, [(sx, sb), (sx, core.y)], MINT, "вызывает", lab_pos=(sx, mid2))
    cx2 = jsf.x + 90
    arrow(cv, [(jsf.x + 90, jb), (jsf.x + 90, mid2), (cx2, mid2), (cx2, core.y)], MINT, "вызывает",
          lab_pos=((jsf.x + 90 + cx2) / 2, mid2))
    px = pg.x + pg.w / 2
    arrow(cv, [(px, jb), (px, pg.y)], "#3184d6", "JDBC", dashed=True, lab_pos=(px, (jb + pg.y) / 2))
    for n in (browser, servlets, jsf, core, pg):
        n.draw(cv)
    cv.width = jsf.x + jsf.w + 64
    cv.height = core.y + core.h + 66
    cv.save(OUT / "architecture.svg", "Архитектура: браузер, два веб-модуля, общее ядро и PostgreSQL")


def areas() -> None:
    """Области попадания двух вариантов задания при R = 2."""
    cv = Canvas(1240, 800, BG)
    header(cv, "Попал или нет", "Области двух вариантов задания. Жёлтые точки попали, красные мимо", th(VIOLET, VIOLET), "HIT!")
    unit = 105          # пикселей на R / 2
    variants = (
        (330, "Сервлеты и JSP", "квадрат, четверть круга, треугольник", "X от -5 до 5, Y от -5 до 3",
         lambda x, y: ((VIOLET, f"M{x} {y}h{-2 * unit}v{2 * unit}h{2 * unit}z"),
                       (MINT, f"M{x} {y}h{-unit}a{unit} {unit} 0 0 1 {unit} {-unit}z"),
                       (CORAL, f"M{x} {y}v{-unit}l{unit} {unit}z")), [(-1.2, 1.1, 1), (-.45, -.4, 1), (1.1, -1.2, 0)]),
        (910, "JSF и PrimeFaces", "прямоугольник, треугольник, четверть круга", "X от -3 до 3, Y от -5 до 3",
         lambda x, y: ((VIOLET, f"M{x} {y}h{-unit}v{-2 * unit}h{unit}z"),
                       (MINT, f"M{x} {y}v{-unit}a{unit} {unit} 0 0 1 {unit} {unit}z"),
                       (CORAL, f"M{x} {y}h{2 * unit}L{x} {y + unit}z")), [(-.5, -1.4, 1), (.7, .3, 1), (-1.3, .9, 0)]),
    )
    for cx, name, shapes, ranges, paths, points in variants:
        cy, half = 455, 2 * unit + 45
        cv.text(cx, 160, name, 21, 700, INK, anchor="middle")
        cv.text(cx, 184, shapes, 13, 400, MUTED, anchor="middle")
        grid = "".join(f"M{cx + k * unit} {cy - half + 12}V{cy + half - 12}M{cx - half + 12} {cy + k * unit}H{cx + half - 12}"
                       for k in (-2, -1, 1, 2))
        cv.add(f'<path d="{grid}" stroke="{INK}" stroke-opacity=".22" stroke-width="1.6" stroke-dasharray="1 6" '
               f'stroke-linecap="round"/>')
        for color, d in paths(cx, cy):
            cv.add(f'<path d="{d}" transform="translate(6 6)" fill="{INK}"/>')
        for color, d in paths(cx, cy):
            cv.add(f'<path d="{d}" fill="{color}" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>')
        cv.add(f'<path d="M{cx - half} {cy}H{cx + half}M{cx} {cy + half}V{cy - half}" stroke="{INK}" stroke-width="2.6"/>'
               f'<path d="M{cx + half + 12} {cy}l-16 -7v14zM{cx} {cy - half - 12}l-7 16h14z" fill="{INK}"/>')
        cv.text(cx + half + 8, cy - 14, "X", 15, 700, INK, anchor="middle")
        cv.text(cx + 20, cy - half - 2, "Y", 15, 700, INK, anchor="middle")
        for k, lab in ((-2, "-R"), (-1, "-R/2"), (1, "R/2"), (2, "R")):
            for px, py, anchor in ((cx + k * unit, cy + 24, "middle"), (cx + 12, cy - k * unit + 5, "start")):
                lw = text_width(lab, 12.5, weight=700) + 8
                left = px - lw / 2 if anchor == "middle" else px - 4
                cv.add(f'<rect x="{left:.1f}" y="{py - 13}" width="{lw:.1f}" height="17" rx="5" fill="#fffdf8" '
                       f'stroke="{INK}" stroke-width="1.4"/>')
                cv.text(px, py, lab, 12.5, 700, INK, anchor=anchor)
        for px, py, hit in points:
            cv.add(f'<circle cx="{cx + px * unit}" cy="{cy + py * unit}" r="8" fill="{"#ffe14d" if hit else "#ff4d6d"}" '
                   f'stroke="{INK}" stroke-width="2.6"/>')
        cv.text(cx, 742, ranges, 13, 700, MUTED, anchor="middle")
    cv.add(f'<path d="M620 150V740" stroke="{INK}" stroke-opacity=".25" stroke-width="2" stroke-dasharray="2 8" '
           f'stroke-linecap="round"/>')
    cv.save(OUT / "areas.svg", "Области попадания двух вариантов")


if __name__ == "__main__":
    architecture()
    areas()
