"""Общий стиль графиков портфолио: тот же мир, что и на обложках.

Зернистый тёмный фон с цветными бликами, рукописный заголовок с тенью, «экран» в толстой
рамке, печатная машинка в подписях и комиксовая вспышка для главного числа.
Нужны только numpy, matplotlib и Pillow; шрифты лежат рядом в fonts/ (лицензия OFL).
"""
from __future__ import annotations

import io
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager as fm
from matplotlib.colors import LinearSegmentedColormap, to_rgb
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle
from matplotlib.transforms import ScaledTranslation
from PIL import Image

FONTS = Path(__file__).resolve().parent / "fonts"
TITLE, TYPE, COMIC, FAT = "Pacifico", "Anonymous Pro", "Bangers", "Dela Gothic One"
DPI = 150


def _pal(bg, glows, accent, colors, ink, paper="#fdf1dc", dark=False, cream="#fbe8c8", burst=None):
    base = {"bg": bg, "glows": glows, "accent": accent, "c": colors, "ink": ink, "paper": paper, "cream": cream,
            "dark": dark, "burst": burst or "#ffe2b0"}
    base["fg"] = "#f7ece4" if dark else ink
    base["muted"] = "#a8928c" if dark else _mix(ink, paper, 0.42)
    base["grid"] = "#3a2020" if dark else _mix(ink, paper, 0.84)
    base["quiet"] = "#5a4644" if dark else _mix(ink, paper, 0.72)
    return base


def _mix(a, b, t):
    a, b = np.array(to_rgb(a)), np.array(to_rgb(b))
    return matplotlib.colors.to_hex(a * (1 - t) + b * t)


PALETTES = {
    # bg: два цвета градиента; glows: (x, y, радиус, цвет, сила); c: цвета рядов на экране
    "telco": _pal(("#0b0a2e", "#2a1b8a"), [(0, .7, .45, "#ff4a1c", .6), (.62, .98, .4, "#19a3ff", .5),
                                         (.95, .1, .5, "#7b3cff", .5)],
                  "#ff7a2b", ["#ff7a2b", "#3b2fd0", "#19b4e6", "#ffc94d", "#c13c8f"], "#140b4a", "#fff3e0"),
    "arima": _pal(("#04180f", "#1b7a4a"), [(0, .8, .4, "#ff4a1c", .5), (.55, 1, .4, "#e8c872", .4),
                                         (.95, .05, .5, "#3ddc84", .35)],
                  "#e8a93a", ["#1b7a4a", "#e2583e", "#e8a93a", "#2f6fb5", "#8a4fbf", "#7a6a58", "#19a7a0"],
                  "#0b2a1a"),
    "kion": _pal(("#0b0911", "#3a1670"), [(0, .4, .45, "#ff7a45", .5), (.5, 1, .45, "#ff2e93", .5),
                                        (.98, .3, .5, "#7b3cff", .7)],
                 "#ff2e93", ["#ff2e93", "#7b3cff", "#ff7a45", "#ffc857", "#35b8e0"], "#1d0b33", "#fff1f5",
                 cream="#ffe9f3"),
    "sephora": _pal(("#120d22", "#4a3a8a"), [(0, .7, .4, "#3f8f7a", .5), (.55, .0, .45, "#ffd24a", .32),
                                           (.95, .9, .5, "#b9a4ff", .5)],
                    "#a88cff", ["#9478f0", "#ffc93c", "#ff7a66", "#35b58f", "#e36bb0"], "#1a1033", "#f8f2ff",
                    cream="#f0e8ff"),
    "movies": _pal(("#04141a", "#0e5c6b"), [(0, .7, .45, "#e2571c", .6), (.55, 1, .4, "#19b5c9", .45),
                                          (.95, .1, .45, "#ff9a3d", .3)],
                   "#ff8a2b", ["#ff8a2b", "#12a3b8", "#0e3b52", "#e0457b", "#f2c14e", "#7b61c9"], "#071a20",
                   "#fff3e0"),
    "re": _pal(("#080000", "#5a0606"), [(0, .8, .35, "#1f5a44", .5), (.6, .0, .5, "#e0121f", .45),
                                      (.98, .8, .4, "#ff2d2d", .4)],
               "#e0121f", ["#ff3b3b", "#ffb347", "#4fc3e8", "#5fd08a", "#b98cff"], "#050202", "#160b0b", dark=True,
               cream="#ffe3d3", burst="#f6d9b8"),
    "insurance": _pal(("#04162a", "#0a7f87"), [(0, .7, .4, "#2f6fd0", .5), (.6, 1, .4, "#ff6b57", .4)],
                      "#ff6b57", ["#0a8f8f", "#ff6b57", "#ffb84d", "#355c9a"], "#06283a"),
}


def setup() -> None:
    """Регистрирует шрифты и базовые настройки matplotlib."""
    for f in FONTS.glob("*.ttf"):
        fm.fontManager.addfont(str(f))
    plt.rcParams.update({"font.family": [TYPE, "DejaVu Sans"], "font.weight": "bold", "font.size": 13,
                         "axes.unicode_minus": False, "axes.labelweight": "bold"})


def _background(w: int, h: int, p: dict, seed: int = 7) -> np.ndarray:
    yy, xx = np.mgrid[0:1:h * 1j, 0:1:w * 1j].astype(np.float32)
    t = np.clip((xx * .75 + yy * .55), 0, 1)[..., None]
    img = np.array(to_rgb(p["bg"][0])) * (1 - t) + np.array(to_rgb(p["bg"][1])) * t
    asp = h / w
    for cx, cy, r, col, a in p["glows"]:
        d2 = (xx - cx) ** 2 + ((yy - (1 - cy)) * asp) ** 2
        k = (np.exp(-d2 / (2 * (r * .42) ** 2)) * a)[..., None]
        img = img * (1 - k) + np.array(to_rgb(col)) * k
    rng = np.random.default_rng(seed)
    noise = rng.normal(0, 1, (h // 2 + 1, w // 2 + 1)).repeat(2, 0).repeat(2, 1)[:h, :w]
    return np.clip(img + noise[..., None] * .028, 0, 1)


class Poster:
    """Холст в дюймах: шапка, экран и сноска. Оси графика создаёт метод ax()."""

    def __init__(self, title: str, subtitle: str, palette: str, size=(12, 7), note: str = "", burst: str = "",
                 burst_at=None):
        setup()
        self.p, self.w, self.h = PALETTES[palette], *size
        p, (w, h) = self.p, size
        self.fig = plt.figure(figsize=size, dpi=DPI)
        bg = self.bg = self.fig.add_axes([0, 0, 1, 1], zorder=-5)
        bg.set(xlim=(0, w), ylim=(0, h))
        bg.axis("off")
        im = bg.imshow(_background(int(w * DPI), int(h * DPI), p), extent=[0, w, 0, h], aspect="auto", zorder=0)
        card = FancyBboxPatch((0, 0), w, h, boxstyle="round,pad=0,rounding_size=0.22", fc="none", ec="none",
                              transform=bg.transData)
        bg.add_patch(card)
        im.set_clip_path(card)
        if not note:
            self._waves()
        lines = note.count("\n") + 1 if note else 0
        self.x0, self.x1 = .42, w - .42
        self.y0, self.y1 = .36 + lines * .23, h - 1.42
        self._title(title, subtitle)
        if note:
            bg.text(.5, .2, note, fontsize=11.5, color=p["cream"], alpha=.85, va="bottom", linespacing=1.35)
        # экран
        sw, sh = self.x1 - self.x0, self.y1 - self.y0
        frame = "#000000" if p["dark"] else p["ink"]
        bg.add_patch(FancyBboxPatch((self.x0 + .06, self.y0 - .07), sw, sh, fc="#000", alpha=.35, ec="none",
                                    boxstyle="round,pad=0,rounding_size=0.16", zorder=2))
        bg.add_patch(FancyBboxPatch((self.x0, self.y0), sw, sh, fc=p["paper"], ec=frame, lw=6.5,
                                    boxstyle="round,pad=0,rounding_size=0.14", zorder=3))
        if p["dark"]:
            bg.add_patch(FancyBboxPatch((self.x0 + .06, self.y0 + .06), sw - .12, sh - .12, fc="none", ec=p["accent"],
                                        lw=1.1, alpha=.7, boxstyle="round,pad=0,rounding_size=0.1", zorder=4))
        self.sparkle(w - .5, h - .42, .15)
        self.sparkle(w - 1.02, h - .78, .08, p["accent"])
        if burst:
            self.burst(burst, *(burst_at or (self.x1 - .75, self.y1 - .12)))

    # ---------------------------------------------------------------- шапка и декор
    def _title(self, title, subtitle):
        p, bg = self.p, self.bg
        size = 31.0
        t = bg.text(.5, self.h - .62, title, fontsize=size, family=TITLE, weight="normal", color=p["cream"],
                    va="center", zorder=8)
        r = self.fig.canvas.get_renderer()
        room = (self.w - 2.0) * DPI
        width = t.get_window_extent(r).width
        if width > room:
            size *= room / width
            t.set_fontsize(size)
        for k in (3, 2, 1):
            off = ScaledTranslation(.013 * k, -.013 * k, self.fig.dpi_scale_trans)
            bg.text(.5, self.h - .62, title, fontsize=size, family=TITLE, weight="normal", color=p["accent"],
                    va="center", zorder=7, transform=bg.transData + off)
        bg.text(.52, self.h - 1.15, subtitle, fontsize=13.5, color="#ffffff", va="center", zorder=8)

    def _waves(self):
        x = np.linspace(self.w * .62, self.w, 300)
        for k, col in enumerate((self.p["accent"], self.p["c"][1], self.p["cream"])):
            y = .1 + .06 * k + .1 * np.sin(x / self.w * 7 + k * .7)
            self.bg.plot(x, y, color=col, lw=1.3, alpha=.45, zorder=1)

    def sparkle(self, x, y, r, color=None):
        a = np.arange(8) * np.pi / 4 + np.pi / 2
        rad = np.where(np.arange(8) % 2 == 0, r, r * .27)
        self.bg.add_patch(Polygon(np.c_[x + rad * np.cos(a), y + rad * np.sin(a)], fc=color or self.p["cream"],
                                  ec="none", zorder=9))

    def burst(self, text, x, y, r=.68, angle=8, layer=None):
        """Комиксовая вспышка. Кириллица набирается широким гротеском: в Bangers её нет."""
        p, n = self.p, 15
        rng = np.random.default_rng(len(text) + 3)
        a = np.arange(2 * n) * np.pi / n
        rad = np.where(np.arange(2 * n) % 2 == 0, r * rng.uniform(.93, 1.08, 2 * n), r * .72)
        pts = np.c_[rad * np.cos(a) * 1.12, rad * np.sin(a)]
        top = self.fig.add_axes([0, 0, 1, 1], zorder=20)
        top.set(xlim=(0, self.w), ylim=(0, self.h))
        top.axis("off")
        top.add_patch(Polygon(pts + [x + .06, y - .07], fc=p["accent"], ec="#120a24", lw=2, joinstyle="miter"))
        top.add_patch(Polygon(pts + [x, y], fc=p["burst"], ec="#120a24", lw=2.4, joinstyle="miter"))
        latin = all(ord(ch) < 0x400 for ch in text)
        longest = max(len(s) for s in text.split("\n"))
        fs = min(25, (78 if latin else 62) / max(longest, 2)) * r / .68 * (1.15 if latin else 1)
        top.text(x, y, text, fontsize=fs, family=[COMIC if latin else FAT, "DejaVu Sans"], weight="normal",
                 color="#120a24", ha="center", va="center", rotation=angle, linespacing=.98)

    # ---------------------------------------------------------------- график
    def ax(self, left=.7, bottom=.55, right=.35, top=.4, x=(0, 1), y=(0, 1), grid=None):
        """Оси внутри экрана. Отступы в дюймах, x и y: доля экрана для нескольких панелей."""
        sw, sh = self.x1 - self.x0, self.y1 - self.y0
        a0, a1 = self.x0 + sw * x[0] + left, self.x0 + sw * x[1] - right
        b0, b1 = self.y0 + sh * y[0] + bottom, self.y0 + sh * y[1] - top
        ax = self.fig.add_axes([a0 / self.w, b0 / self.h, (a1 - a0) / self.w, (b1 - b0) / self.h], zorder=5)
        p = self.p
        ax.set_facecolor("none")
        for s in ax.spines.values():
            s.set_visible(False)
        ax.tick_params(length=0, colors=p["fg"], labelsize=12.5, pad=7)
        ax.xaxis.label.set_color(p["muted"])
        ax.yaxis.label.set_color(p["muted"])
        ax.set_axisbelow(True)
        if grid:
            ax.grid(axis=grid, color=p["grid"], lw=1.3, ls=(0, (1, 3)), dash_capstyle="round")
        return ax

    def label(self, ax, text, dx=0.0, dy=.16):
        """Подпись панели над осями."""
        ax.text(0, 1, text, transform=ax.transAxes + ScaledTranslation(dx, dy, self.fig.dpi_scale_trans),
                fontsize=14, color=self.p["muted"], va="bottom")

    def baseline(self, ax, y=0.0):
        ax.axhline(y, color=self.p["fg"], lw=2.4, zorder=6, solid_capstyle="round")

    def bars(self, ax, pos, val, color, width=.62, horizontal=False, shadow=True):
        """Столбики с чернильным контуром и жёсткой тенью, как в комиксной печати."""
        p = self.p
        cols = [color] * len(val) if isinstance(color, str) else list(color)
        edge = "#000000" if p["dark"] else p["ink"]
        off = ScaledTranslation(.075, -.06 if horizontal else .0, self.fig.dpi_scale_trans)
        for q, v, c in zip(pos, val, cols):
            xy, ww, hh = ((0, q - width / 2), v, width) if horizontal else ((q - width / 2, 0), width, v)
            if shadow:
                ax.add_patch(Rectangle(xy, ww, hh, fc=edge, ec=edge, lw=1.9, alpha=.9 if not p["dark"] else 1,
                                       transform=ax.transData + off, zorder=2, clip_on=False))
            ax.add_patch(Rectangle(xy, ww, hh, fc=c, ec=edge, lw=1.9, zorder=3, clip_on=False))

    def value(self, ax, x, y, text, color=None, size=15, ha="center", va="bottom", dx=0.0, dy=.06, **kw):
        ax.text(x, y, text, fontsize=size, color=color or self.p["fg"], ha=ha, va=va, zorder=8,
                transform=ax.transData + ScaledTranslation(dx, dy, self.fig.dpi_scale_trans), **kw)

    def line(self, ax, x, y, color, lw=3.2, marker=False, outline=True, **kw):
        if outline:
            ax.plot(x, y, color=self.p["paper"], lw=lw + 3, zorder=kw.get("zorder", 4) - .1, solid_capstyle="round")
        ax.plot(x, y, color=color, lw=lw, solid_capstyle="round", solid_joinstyle="round",
                **{"zorder": 4, **kw})
        if marker:
            ax.scatter(x, y, s=62, color=color, edgecolor=self.p["ink"] if not self.p["dark"] else "#000", lw=1.7,
                       zorder=kw.get("zorder", 4) + .2, clip_on=False)

    def legend(self, ax, items, x=0.0, y=1.0, dy=.2, gap=.35):
        """Легенда в строку над осями: [(цвет, подпись), ...]."""
        r = self.fig.canvas.get_renderer()
        px = x * ax.get_window_extent(r).width / DPI
        for col, lab in items:
            tr = ax.transAxes + ScaledTranslation(px, dy, self.fig.dpi_scale_trans)
            ax.scatter([0], [y], s=130, marker="s", color=col, edgecolor=self.p["fg"], lw=1.6, transform=tr,
                       clip_on=False, zorder=9)
            t = ax.text(0, y, lab, fontsize=13, color=self.p["fg"], va="center_baseline", zorder=9,
                        transform=ax.transAxes + ScaledTranslation(px + .16, dy - .005, self.fig.dpi_scale_trans))
            px += .16 + t.get_window_extent(r).width / DPI + gap

    def cmap(self, *colors):
        return LinearSegmentedColormap.from_list("poster", colors)

    def tiles(self, ax, values, texts, cmap, vmin, vmax, xlabels, ylabels, size=14, light_above=None):
        """Тепловая карта плитками с чернильным контуром."""
        p, edge = self.p, "#000000" if self.p["dark"] else self.p["ink"]
        n, m = values.shape
        for i in range(n):
            for j in range(m):
                v = values[i, j]
                if np.isnan(v):
                    ax.text(j, i, "·", ha="center", va="center", color=p["quiet"], fontsize=16)
                    continue
                c = cmap((v - vmin) / (vmax - vmin))
                ax.add_patch(FancyBboxPatch((j - .44, i - .42), .88, .84, fc=c, ec=edge, lw=1.7,
                                            boxstyle="round,pad=0,rounding_size=.07", zorder=3))
                lum = np.dot(c[:3], [.3, .59, .11])
                ax.text(j, i, texts[i][j], ha="center", va="center", fontsize=size,
                        color="#fff8ee" if lum < .5 else "#1a0f14", zorder=4)
        ax.set(xlim=(-.55, m - .45), ylim=(n - .45, -.55))
        ax.set_xticks(range(m), xlabels)
        ax.set_yticks(range(n), ylabels)
        ax.xaxis.tick_top()

    def save(self, path: Path) -> None:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        buf = io.BytesIO()
        self.fig.savefig(buf, dpi=DPI, transparent=True)
        plt.close(self.fig)
        img = Image.open(buf).convert("RGBA")
        img.quantize(256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(path)
