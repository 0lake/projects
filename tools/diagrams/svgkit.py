"""Небольшой набор для рисования схем в SVG в стиле обложек портфолио.

Тёмная сцена с бликами и зерном, на ней экран со схемой: карточки таблиц с чернильным контуром,
ортогональные связи, нотация «воронья лапка» и ромбы Чена.

Шрифты (Pacifico, Anonymous Pro, Bangers, лицензия OFL) лежат в tools/poster/fonts и встраиваются
в SVG подмножеством символов, поэтому схема одинаково выглядит на GitHub и в браузере. Ширина
текста считается по метрикам тех же шрифтов, поэтому подписи не вылезают за карточки.
"""
from __future__ import annotations

import base64
import io
import math
from dataclasses import dataclass, field
from html import escape
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

FONT_DIR = Path(__file__).resolve().parents[1] / "poster" / "fonts"
FAMILIES = {
    ("Anonymous Pro", 400): "AnonymousPro-Regular.ttf",
    ("Anonymous Pro", 700): "AnonymousPro-Bold.ttf",
    ("Pacifico", 400): "Pacifico.ttf",
    ("Bangers", 400): "Bangers.ttf",
}
TYPE, SCALE = "Anonymous Pro", 1.12     # машинопись мельче гротеска, поэтому чуть увеличена
_fonts: dict = {}


def _font(family: str, weight: int) -> TTFont:
    key = (family, weight)
    if key not in _fonts:
        _fonts[key] = TTFont(FONT_DIR / FAMILIES[key])
    return _fonts[key]


def _face(family: str, weight: int) -> tuple[str, int]:
    return (family, 700 if weight >= 500 else 400) if family == TYPE else (family, 400)


def text_width(text: str, size: float, family: str = TYPE, weight: int = 400) -> float:
    f = _font(*_face(family, weight))
    cmap, hmtx, em = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    size = size * SCALE if family == TYPE else size
    return sum(hmtx[cmap[ord(ch)]][0] / em * size if ord(ch) in cmap else .6 * size for ch in text)


@dataclass
class Canvas:
    width: float
    height: float
    bg: str = "#ffffff"
    parts: list = field(default_factory=list)
    used: dict = field(default_factory=dict)   # (family, weight) -> set of chars
    scene: "Scene | None" = None
    title: tuple = ()                          # заголовок, подзаголовок и вспышка

    def add(self, s: str) -> None:
        self.parts.append(s)

    def text(self, x, y, s, size=13, weight=400, fill="#222", family=TYPE, anchor="start", extra=""):
        family, weight = _face(family, weight)
        self.used.setdefault((family, weight), set()).update(s)
        fam = f"'{family}','Courier New',monospace" if family == TYPE else f"'{family}',cursive"
        size = round(size * SCALE, 2) if family == TYPE else size
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-size="{size}" font-weight="{weight}" '
                 f'fill="{fill}" text-anchor="{anchor}" {extra}>{escape(s)}</text>')

    def _font_css(self) -> str:
        css = []
        for (family, weight), chars in self.used.items():
            f = TTFont(FONT_DIR / FAMILIES[(family, weight)])
            opts = subset.Options()
            opts.flavor = "woff2"
            sb = subset.Subsetter(opts)
            sb.populate(text="".join(chars))
            sb.subset(f)
            buf = io.BytesIO()
            f.flavor = "woff2"
            f.save(buf)
            data = base64.b64encode(buf.getvalue()).decode()
            css.append(f"@font-face{{font-family:'{family}';font-weight:{weight};"
                       f"src:url(data:font/woff2;base64,{data}) format('woff2');}}")
        return "".join(css)

    def svg(self, title: str = "") -> str:
        body, self.parts = self.parts, []
        _draw_header(self, *self.title)
        top, self.parts = self.parts, body
        self.height += LIFT
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width:.0f}" height="{self.height:.0f}" '
                f'viewBox="0 0 {self.width:.0f} {self.height:.0f}" role="img">')
        if title:
            head += f"<title>{escape(title)}</title>"
        sc, w, h = self.scene, self.width, self.height
        grads = "".join(
            f'<radialGradient id="g{i}" gradientUnits="userSpaceOnUse" cx="{x * w:.0f}" cy="{y * h:.0f}" r="{r * w:.0f}">'
            f'<stop offset="0" stop-color="{c}" stop-opacity="{o}"/><stop offset=".5" stop-color="{c}" '
            f'stop-opacity="{o * .4:.2f}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
            for i, (x, y, r, c, o) in enumerate(sc.glows))
        defs = ("<defs><style>" + self._font_css() + "</style>"
                f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{sc.bg[0]}"/>'
                f'<stop offset="1" stop-color="{sc.bg[1]}"/></linearGradient>{grads}'
                f'<clipPath id="card"><rect width="{w:.0f}" height="{h:.0f}" rx="24"/></clipPath>'
                '<filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" '
                'baseFrequency=".8" numOctaves="2" seed="11"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 .95  '
                '0 0 0 0 .9  0 0 0 .75 -.28"/></filter></defs>')
        glow = "".join(f'<rect width="100%" height="100%" fill="url(#g{i})"/>' for i in range(len(sc.glows)))
        # экран: тень, рамка, бумага
        x, y, sw, sh = 20, 104, w - 40, h - 124
        bg = (f'<g clip-path="url(#card)"><rect width="100%" height="100%" fill="url(#bg)"/>{glow}'
              '<rect width="100%" height="100%" filter="url(#grain)" opacity=".5"/></g>'
              f'<rect x="{x + 5}" y="{y + 7}" width="{sw:.0f}" height="{sh:.0f}" rx="16" fill="#000" opacity=".35"/>'
              f'<rect x="{x}" y="{y}" width="{sw:.0f}" height="{sh:.0f}" rx="16" fill="{self.bg}" '
              f'stroke="{sc.ink}" stroke-width="8"/>')
        return head + defs + bg + f'<g transform="translate(0 {LIFT})">' + "".join(self.parts) + "</g>" + "".join(top) + "</svg>"

    def save(self, path: Path, title: str = "") -> None:
        Path(path).write_text(self.svg(title), encoding="utf-8")


@dataclass
class Scene:
    """Фон схемы: цвета берутся с обложки проекта."""
    bg: tuple            # два цвета диагонального градиента
    glows: list          # (x, y, радиус, цвет, непрозрачность), координаты и радиус в долях ширины и высоты
    accent: str          # тень заголовка
    ink: str             # рамка экрана
    cream: str = "#fbe8c8"


# ---------------------------------------------------------------- карточки таблиц


@dataclass
class Col:
    name: str
    type: str = ""
    key: str = ""        # "PK", "FK", "PK FK", ""
    note: str = ""


@dataclass
class Theme:
    head: str          # фон заголовка
    head2: str         # второй цвет градиента заголовка
    accent: str        # цвет линий связей
    pk: str = "#e8a33d"
    fk: str = "#4c7fd6"
    ink: str = "#1f1a2b"
    muted: str = "#7a7488"
    stripe: str = "#f6f4f9"
    border: str = "#e3dfea"
    chip: str = "#f0edf5"
    scene: Scene | None = None


ROW, HEAD, PAD = 27, 42, 14
SHADOW = 6      # жёсткая тень карточек: связи справа и снизу начинаются от её края
LIFT = 26       # воздух между рамкой экрана и схемой


class Table:
    def __init__(self, name: str, cols: list[Col], x: float, y: float, theme: Theme, kind: str = "table",
                 stereotype: str = "", width: float | None = None):
        self.name, self.cols, self.x, self.y, self.t = name, cols, x, y, theme
        self.kind, self.stereotype = kind, stereotype
        name_w = max([text_width(c.name, 13, weight=700) for c in cols] + [0])
        type_w = max([text_width(c.type, 11.5) for c in cols] + [0])
        note_w = max([text_width(c.note, 10.5, weight=500) + 14 for c in cols if c.note] + [0])
        self.badge_w = 34 if kind == "table" else 0
        self.cx_type = PAD + self.badge_w + name_w + 18
        self.cx_note = self.cx_type + type_w + (16 if note_w else 0)
        auto = self.cx_note + note_w + PAD
        title_w = text_width(name, 15, weight=700) + 70
        self.w = width or max(auto, title_w, 150)
        self.h = HEAD + ROW * len(cols) + 8

    def row_y(self, i: int) -> float:
        return self.y + HEAD + ROW * i + ROW / 2 + 4

    def anchor(self, col: str | int | None, side: str) -> tuple[float, float]:
        if col is None:
            y = self.y + HEAD / 2
        else:
            i = col if isinstance(col, int) else [c.name for c in self.cols].index(col)
            y = self.row_y(i)
        x = self.x if side == "l" else self.x + self.w + SHADOW
        return x, y

    def draw(self, cv: Canvas) -> None:
        t, x, y, w, h = self.t, self.x, self.y, self.w, self.h
        cv.add(f'<rect x="{x + 6}" y="{y + 6}" width="{w:.1f}" height="{h}" rx="9" fill="{t.ink}"/>'
               f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h}" rx="9" fill="#fffdf8"/>')
        cv.add(f'<path d="M{x} {y + 9}a9 9 0 0 1 9 -9h{w - 18:.1f}a9 9 0 0 1 9 9v{HEAD - 9}h{-w:.1f}z" '
               f'fill="{t.head}"/>')
        ty = y + HEAD / 2 + 5
        if self.kind == "table":
            gx, gy = x + PAD, y + HEAD / 2 - 7
            cv.add(f'<g fill="none" stroke="#fff" stroke-opacity=".9" stroke-width="1.4"><rect x="{gx}" y="{gy}" '
                   f'width="16" height="14" rx="2.5"/><path d="M{gx} {gy + 5}h16M{gx + 6} {gy + 5}v9"/></g>')
            cv.text(x + PAD + 25, ty, self.name, 15, 700, "#fff")
            cv.text(x + w - PAD, ty - 0.5, f"{len(self.cols)}", 11, 600, "#ffffffb0", anchor="end")
        else:
            if self.stereotype:
                cv.text(x + PAD, y + 15, f"«{self.stereotype}»", 10, 500, "#ffffffc8")
                cv.text(x + PAD, y + 33, self.name, 14.5, 700, "#fff")
            else:
                cv.text(x + PAD, ty, self.name, 15, 700, "#fff")
        for i, c in enumerate(self.cols):
            ry = y + HEAD + ROW * i + 4
            if i % 2 == 1:
                cv.add(f'<rect x="{x + 1}" y="{ry}" width="{w - 2:.1f}" height="{ROW}" fill="{t.stripe}"/>')
            cy = ry + ROW / 2 + 4.5
            if self.kind == "table" and c.key:
                bx = x + PAD
                for k in c.key.split():
                    col = t.pk if k == "PK" else t.fk
                    if k == "PK":
                        cv.add(f'<g stroke="{col}" stroke-width="2.3" fill="none" stroke-linecap="round">'
                               f'<circle cx="{bx + 4}" cy="{cy - 4.5}" r="3.4"/><path d="M{bx + 7.4} {cy - 4.5}h7'
                               f'M{bx + 12} {cy - 4.5}v3"/></g>')
                    else:
                        cv.add(f'<g stroke="{col}" stroke-width="2.3" fill="none" stroke-linecap="round">'
                               f'<path d="M{bx + 1} {cy - 4.5}h12M{bx + 9} {cy - 8.5}l4 4l-4 4"/></g>')
                    bx += 16 if len(c.key.split()) > 1 else 0
            nx = x + PAD + self.badge_w
            cv.text(nx, cy, c.name, 13, 700, t.ink)
            if c.type:
                cv.text(x + self.cx_type, cy, c.type, 11.5, 400, t.muted)
            if c.note:
                nw = text_width(c.note, 10.5, weight=500) + 12
                cv.add(f'<rect x="{x + self.cx_note:.1f}" y="{cy - 12.5}" width="{nw:.1f}" height="17" rx="8.5" '
                       f'fill="{t.chip}"/>')
                cv.text(x + self.cx_note + 6, cy - 0.5, c.note, 10.5, 500, t.ink)
        cv.add(f'<path d="M{x} {y + HEAD}h{w:.1f}" stroke="{t.ink}" stroke-width="2.2"/>'
               f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h}" rx="9" fill="none" stroke="{t.ink}" '
               f'stroke-width="2.4"/>')


# ---------------------------------------------------------------- связи


def ortho(points: list[tuple[float, float]], r: float = 10) -> str:
    """Ломаная из горизонтальных и вертикальных отрезков со скруглёнными углами."""
    d = f"M{points[0][0]:.1f} {points[0][1]:.1f}"
    for i in range(1, len(points) - 1):
        (x0, y0), (x1, y1), (x2, y2) = points[i - 1], points[i], points[i + 1]
        l1 = max(abs(x1 - x0), abs(y1 - y0))
        l2 = max(abs(x2 - x1), abs(y2 - y1))
        rr = min(r, l1 / 2, l2 / 2)
        if rr < 0.5:
            d += f"L{x1:.1f} {y1:.1f}"
            continue
        ax = x1 - rr * ((x1 > x0) - (x1 < x0))
        ay = y1 - rr * ((y1 > y0) - (y1 < y0))
        bx = x1 + rr * ((x2 > x1) - (x2 < x1))
        by = y1 + rr * ((y2 > y1) - (y2 < y1))
        d += f"L{ax:.1f} {ay:.1f}Q{x1:.1f} {y1:.1f} {bx:.1f} {by:.1f}"
    d += f"L{points[-1][0]:.1f} {points[-1][1]:.1f}"
    return d


def route(a: tuple[float, float], sa: str, b: tuple[float, float], sb: str, mid: float | None = None,
          out: float = 26) -> list[tuple[float, float]]:
    """Маршрут между двумя боковыми точками. sa/sb: 'l' или 'r'. mid задаёт x вертикального участка."""
    (x1, y1), (x2, y2) = a, b
    d1 = 1 if sa == "r" else -1
    d2 = 1 if sb == "r" else -1
    if mid is None:
        if sa != sb:
            mid = (x1 + x2) / 2
        else:
            mid = (max(x1, x2) + out) if sa == "r" else (min(x1, x2) - out)
    if abs(y1 - y2) < 0.5 and sa != sb:
        return [(x1, y1), (x2, y2)]
    return [(x1, y1), (mid, y1), (mid, y2), (x2, y2)]


def end_mark(cv: Canvas, p: tuple[float, float], side: str, kind: str, color: str, bg: str = "#fff") -> None:
    """Обозначение кратности на конце линии. side: с какой стороны карточки линия входит ('l'/'r').

    kind: 'one' (||), 'zero_one' (o|), 'many' (|<), 'zero_many' (o<), 'none'.
    """
    x, y = p
    s = 1 if side == "r" else -1      # направление наружу от карточки
    parts = []
    if kind in ("many", "zero_many"):
        parts.append(f"M{x + 12 * s} {y}L{x} {y - 7}M{x + 12 * s} {y}L{x} {y + 7}M{x + 12 * s} {y}L{x} {y}")
    if kind in ("one", "zero_one"):
        parts.append(f"M{x + 7 * s} {y - 7}V{y + 7}")
    if kind == "one":
        parts.append(f"M{x + 12 * s} {y - 7}V{y + 7}")
    if kind == "many":
        parts.append(f"M{x + 16 * s} {y - 7}V{y + 7}")
    if parts:
        cv.add(f'<path d="{"".join(parts)}" stroke="{color}" stroke-width="2.3" fill="none" stroke-linecap="round"/>')
    if kind in ("zero_one", "zero_many"):
        cx = x + (19 if kind == "zero_many" else 15) * s
        cv.add(f'<circle cx="{cx}" cy="{y}" r="4.3" fill="{bg}" stroke="{color}" stroke-width="2.3"/>')


def link(cv: Canvas, a: Table, acol, b: Table, bcol, a_kind: str, b_kind: str, color: str, sa: str | None = None,
         sb: str | None = None, mid: float | None = None, label: str = "", dashed: bool = False,
         label_at: float = 0.5, label_dy: float = -7, bg: str = "#fff") -> None:
    """Связь от колонки acol таблицы a к колонке bcol таблицы b с кратностями на концах."""
    if sa is None or sb is None:
        if a.x + a.w <= b.x:
            sa, sb = "r", "l"
        elif b.x + b.w <= a.x:
            sa, sb = "l", "r"
        else:
            sa = sb = "r"
    pa, pb = a.anchor(acol, sa), b.anchor(bcol, sb)
    pts = route(pa, sa, pb, sb, mid)
    dash = ' stroke-dasharray="6 5"' if dashed else ""
    cv.parts.insert(0, f'<path d="{ortho(pts)}" stroke="{color}" stroke-width="2.3" fill="none"{dash} '
                       f'stroke-linejoin="round"/>')
    end_mark(cv, pa, sa, a_kind, color, bg)
    end_mark(cv, pb, sb, b_kind, color, bg)
    if label:
        # подпись на самом длинном участке
        segs = list(zip(pts, pts[1:]))
        (x0, y0), (x1, y1) = max(segs, key=lambda s: abs(s[1][0] - s[0][0]) + abs(s[1][1] - s[0][1]))
        lx, ly = x0 + (x1 - x0) * label_at, y0 + (y1 - y0) * label_at
        lw = text_width(label, 10.5, weight=600) + 12
        if abs(x1 - x0) >= abs(y1 - y0):
            cv.add(f'<rect x="{lx - lw / 2:.1f}" y="{ly - 9 + label_dy:.1f}" width="{lw:.1f}" height="17" rx="8.5" '
                   f'fill="{bg}" stroke="{color}" stroke-opacity=".35"/>')
            cv.text(lx, ly + 3.5 + label_dy, label, 10.5, 600, color, anchor="middle")
        else:
            cv.add(f'<rect x="{lx - lw / 2:.1f}" y="{ly - 9:.1f}" width="{lw:.1f}" height="17" rx="8.5" fill="{bg}" '
                   f'stroke="{color}" stroke-opacity=".35"/>')
            cv.text(lx, ly + 3.5, label, 10.5, 600, color, anchor="middle")


def legend(cv: Canvas, x: float, y: float, theme: Theme, bg: str = "#fff", extra: list[str] | None = None) -> None:
    """Легенда: ключи и кратности."""
    t = theme
    cv.add(f'<g stroke="{t.pk}" stroke-width="2.3" fill="none" stroke-linecap="round"><circle cx="{x + 4}" cy="{y - 4.5}" '
           f'r="3.4"/><path d="M{x + 7.4} {y - 4.5}h7M{x + 12} {y - 4.5}v3"/></g>')
    cv.text(x + 22, y, "первичный ключ", 11.5, 500, t.muted)
    x2 = x + 22 + text_width("первичный ключ", 11.5, weight=500) + 22
    cv.add(f'<g stroke="{t.fk}" stroke-width="2.3" fill="none" stroke-linecap="round"><path d="M{x2 + 1} {y - 4.5}h12'
           f'M{x2 + 9} {y - 8.5}l4 4l-4 4"/></g>')
    cv.text(x2 + 22, y, "внешний ключ", 11.5, 500, t.muted)
    x3 = x2 + 22 + text_width("внешний ключ", 11.5, weight=500) + 30
    for kind, lab in (("one", "ровно один"), ("zero_one", "ноль или один"), ("zero_many", "ноль или много"),
                      ("many", "один или много")):
        cv.add(f'<path d="M{x3} {y - 4.5}h34" stroke="{t.accent}" stroke-width="2.3"/>')
        end_mark(cv, (x3 + 34, y - 4.5), "l", kind, t.accent, bg)
        cv.text(x3 + 42, y, lab, 11.5, 500, t.muted)
        x3 += 42 + text_width(lab, 11.5, weight=500) + 24
    for e in extra or []:
        cv.text(x3, y, e, 11.5, 500, t.muted)
        x3 += text_width(e, 11.5, weight=500) + 24


def header(cv: Canvas, title: str, subtitle: str, theme: Theme, burst: str = "") -> None:
    """Задаёт сцену, заголовок, подзаголовок и текст комиксовой вспышки (латиницей)."""
    cv.scene, cv.title = theme.scene, (title, subtitle, burst)


def _draw_header(cv: Canvas, title: str, subtitle: str, burst: str) -> None:
    sc = cv.scene
    for k in (4, 3, 2, 1, 0):
        cv.text(34 + k, 54 + k, title, 34, 400, sc.accent if k else sc.cream, "Pacifico")
    cv.text(37, 86, subtitle, 13.5, 700, "#ffffff")
    w = cv.width

    def star(cx, cy, r, color):
        pts = " ".join(f"{cx + (r if i % 2 == 0 else r * .27) * math.sin(i * math.pi / 4):.1f},"
                       f"{cy - (r if i % 2 == 0 else r * .27) * math.cos(i * math.pi / 4):.1f}" for i in range(8))
        cv.add(f'<polygon points="{pts}" fill="{color}"/>')

    if burst:
        n, cx, cy = 14, w - 92, 60
        pts = []
        for i in range(2 * n):
            r = 47 * (.92 + .16 * ((i * 37) % 11) / 10) if i % 2 == 0 else 34
            pts.append((r * 1.15 * math.sin(i * math.pi / n), -r * math.cos(i * math.pi / n)))
        for d, fill in ((4, sc.accent), (0, "#ffe2b0")):
            cv.add(f'<polygon points="{" ".join(f"{cx + px + d:.1f},{cy + py + d:.1f}" for px, py in pts)}" '
                   f'fill="{fill}" stroke="#120a24" stroke-width="2.6"/>')
        cv.text(cx, cy + 9, burst, 27, 400, "#120a24", "Bangers", anchor="middle",
                extra=f'transform="rotate(-8 {cx} {cy})"')
        star(w - 190, 40, 13, sc.cream)
        star(w - 222, 72, 7, sc.accent)


# ---------------------------------------------------------------- инфологическая модель


class Diamond:
    """Связь в нотации Чена: ромб с названием и (необязательно) атрибутами под ним."""

    def __init__(self, name: str, cx: float, cy: float, theme: Theme, attrs: str = "", fill: str = "#ffd977",
                 stroke: str | None = None):
        self.name, self.cx, self.cy, self.t, self.attrs = name, cx, cy, theme, attrs
        self.fill, self.stroke = fill, stroke or theme.ink
        self.w = max(text_width(name, 13, weight=700) + 70, text_width(attrs, 10.5, weight=700) * 2 + 20)
        self.h = 74 if attrs else 54
        self.x, self.y = cx - self.w / 2, cy - self.h / 2

    def anchor(self, side: str) -> tuple[float, float]:
        return {"l": (self.x, self.cy), "r": (self.x + self.w, self.cy), "t": (self.cx, self.y),
                "b": (self.cx, self.y + self.h)}[side]

    def draw(self, cv: Canvas) -> None:
        x, y, w, h, cx, cy = self.x, self.y, self.w, self.h, self.cx, self.cy
        r = 6
        cv.add(f'<path d="M{cx + 5} {y + 5}l{w / 2} {h / 2}l{-w / 2} {h / 2}l{-w / 2} {-h / 2}z" fill="{self.t.ink}"/>'
               f'<path d="M{cx} {y + r * .3}L{x + w - r} {cy - r * .3}Q{x + w} {cy} {x + w - r} '
               f'{cy + r * .3}L{cx} {y + h - r * .3}L{x + r} {cy + r * .3}Q{x} {cy} {x + r} {cy - r * .3}Z" '
               f'fill="{self.fill}" stroke="{self.stroke}" stroke-width="2.4" stroke-linejoin="round"/>')
        cv.text(cx, cy + (0 if self.attrs else 4.5), self.name, 13.5, 700, self.t.ink, anchor="middle")
        if self.attrs:
            cv.text(cx, cy + 15, self.attrs, 10.5, 700, self.t.ink, anchor="middle")


def mid_anchor(tb: Table, side: str) -> tuple[float, float]:
    """Середина стороны карточки сущности."""
    return {"l": (tb.x, tb.y + tb.h / 2), "r": (tb.x + tb.w + SHADOW, tb.y + tb.h / 2), "t": (tb.x + tb.w / 2, tb.y),
            "b": (tb.x + tb.w / 2, tb.y + tb.h + SHADOW)}[side]


def chip(cv: Canvas, x: float, y: float, text: str, color: str, bg: str = "#fff") -> None:
    w = text_width(text, 11, weight=700) + 14
    cv.add(f'<rect x="{x - w / 2:.1f}" y="{y - 9.5:.1f}" width="{w:.1f}" height="19" rx="9.5" fill="{bg}" '
           f'stroke="{color}" stroke-width="1.2"/>')
    cv.text(x, y + 4, text, 11, 700, color, anchor="middle")


def connect(cv: Canvas, a: tuple[float, float], sa: str, b: tuple[float, float], sb: str, color: str,
            card_a: str = "", card_b: str = "", mid: float | None = None, bg: str = "#fff", dashed: bool = False) -> None:
    """Линия между двумя точками (стороны l/r/t/b) с подписями кратности у концов."""
    (x1, y1), (x2, y2) = a, b
    horiz = {"l", "r"}
    if sa in horiz and sb in horiz:
        pts = route(a, sa, b, sb, mid)
    elif sa in {"t", "b"} and sb in {"t", "b"}:
        m = (y1 + y2) / 2 if mid is None else mid
        pts = [(x1, y1), (x1, m), (x2, m), (x2, y2)] if abs(x1 - x2) > 0.5 else [(x1, y1), (x2, y2)]
    elif sa in horiz:
        pts = [(x1, y1), (x2, y1), (x2, y2)]
    else:
        pts = [(x1, y1), (x1, y2), (x2, y2)]
    dash = ' stroke-dasharray="6 5"' if dashed else ""
    cv.parts.insert(0, f'<path d="{ortho(pts)}" stroke="{color}" stroke-width="2.3" fill="none"{dash}/>')

    def off(p, side, d=24):
        x, y = p
        return {"l": (x - d, y - 12), "r": (x + d, y - 12), "t": (x + 16, y - d + 4), "b": (x + 16, y + d - 2)}[side]
    if card_a:
        chip(cv, *off(a, sa), card_a, color, bg)
    if card_b:
        chip(cv, *off(b, sb), card_b, color, bg)
