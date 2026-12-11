"""Схема архитектуры для java/web-area-checker."""
from pathlib import Path

from svgkit import Canvas, Col, Table, Theme, header, ortho, text_width

OUT = Path(__file__).resolve().parents[2] / "java/web-area-checker/docs"
BG = "#f7f5ff"
INK, MUTED = "#1a1445", "#6b6884"


def th(h1, h2):
    return Theme(head=h1, head2=h2, accent=h2, ink=INK, muted=MUTED, stripe="#f7f6fd", border="#e4e1f3",
                 chip="#efedf9")


def box(name, st, rows, x, y, t, w=None):
    return Table(name, [Col(a, note=b) for a, b in rows], x, y, t, kind="module", stereotype=st, width=w)


def arrow(cv, pts, color, label="", dashed=False, lab_pos=None):
    dash = ' stroke-dasharray="6 5"' if dashed else ""
    cv.parts.insert(0, f'<path d="{ortho(pts)}" stroke="{color}" stroke-width="1.9" fill="none"{dash}/>')
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    if x0 == x1:
        s = 1 if y1 > y0 else -1
        cv.add(f'<path d="M{x1 - 6} {y1 - 10 * s}L{x1} {y1}L{x1 + 6} {y1 - 10 * s}z" fill="{color}"/>')
    if label:
        lx, ly = lab_pos
        lw = text_width(label, 11, weight=600) + 16
        cv.add(f'<rect x="{lx - lw / 2:.1f}" y="{ly - 10}" width="{lw:.1f}" height="20" rx="10" fill="#fff" '
               f'stroke="{color}" stroke-opacity=".45"/>')
        cv.text(lx, ly + 4, label, 11, 600, color, anchor="middle")


def architecture() -> None:
    cv = Canvas(1180, 760, BG)
    header(cv, 64, 46, "Архитектура", "Два веб-модуля на общем ядре: сервлеты с JSP и JSF с базой данных",
           th("#4b3fb8", "#6c5ce7"))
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
               64, 600, th("#0d7a5f", "#16a983"), 0)
    core.w = jsf.x - 80 + 220 - 64
    pg = box("PostgreSQL", "база данных", [("points", "точки по сессиям")], 0, 600, th("#1f5fae", "#3184d6"))
    pg.x = jsf.x + jsf.w - pg.w
    core.w = pg.x - 70 - core.x
    c1, c2 = "#6c5ce7", "#4b3fb8"
    bx, by = browser.x + browser.w / 2, browser.y + browser.h
    sx, jx = servlets.x + servlets.w / 2, jsf.x + jsf.w / 2
    mid = (by + servlets.y) / 2
    arrow(cv, [(bx - 40, by), (bx - 40, mid), (sx, mid), (sx, servlets.y)], c1, "HTTP", lab_pos=((bx - 40 + sx) / 2, mid))
    arrow(cv, [(bx + 40, by), (bx + 40, mid), (jx, mid), (jx, jsf.y)], c2, "HTTP + AJAX",
          lab_pos=((bx + 40 + jx) / 2, mid))
    sb, jb = servlets.y + servlets.h, jsf.y + jsf.h
    mid2 = (sb + core.y) / 2
    arrow(cv, [(sx, sb), (sx, core.y)], "#16a983", "вызывает", lab_pos=(sx, mid2))
    cx2 = jsf.x + 90
    arrow(cv, [(jsf.x + 90, jb), (jsf.x + 90, mid2), (cx2, mid2), (cx2, core.y)], "#16a983", "вызывает",
          lab_pos=((jsf.x + 90 + cx2) / 2, mid2))
    px = pg.x + pg.w / 2
    arrow(cv, [(px, jb), (px, pg.y)], "#3184d6", "JDBC", dashed=True, lab_pos=(px, (jb + pg.y) / 2))
    for n in (browser, servlets, jsf, core, pg):
        n.draw(cv)
    cv.width = jsf.x + jsf.w + 64
    cv.height = core.y + core.h + 60
    cv.save(OUT / "architecture.svg", "Архитектура: браузер, два веб-модуля, общее ядро и PostgreSQL")


if __name__ == "__main__":
    architecture()
