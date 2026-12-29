"""Forecast plots in the shared poster style of the portfolio.

Redraw the README figures:  python -m arima_gdp.plots
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

for _parent in Path(__file__).resolve().parents:
    if (_parent / "tools" / "poster" / "poster.py").exists():
        sys.path.insert(0, str(_parent / "tools" / "poster"))
        break
from poster import Poster  # noqa: E402

STYLE = {"ARIMA": 3, "SARIMA": 4, "AutoARIMA": 6, "ARIMAX": 2, "SARIMAX": 1, "Naive": 5, "Seasonal naive": 5}
TITLES = {
    "ARIMA": "ARIMA рисует прямую вверх", "SARIMA": "SARIMA уходит вниз и не замечает кризис",
    "AutoARIMA": "AutoARIMA держится за среднее", "ARIMAX": "ARIMAX видит ковид, но смягчает его",
    "SARIMAX": "SARIMAX ближе всех к факту",
}


def _num(value: float, digits: int = 2) -> str:
    return f"{value:.{digits}f}".replace(".", ",").replace("-", "−")


def _time(series):
    return series.index.to_timestamp()


def _axes(fig, **kw):
    ax = fig.ax(left=.95, bottom=.6, right=.45, grid="y", **kw)
    ax.axhline(0, color=fig.p["ink"], lw=1.6, zorder=2)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%".replace("-", "−"))
    return ax


def plot_forecast(name, y_train, y_test, y_pred, out: Path):
    error = float(np.abs(np.asarray(y_test) - np.asarray(y_pred)).mean())
    _forecast(name, y_train, y_test, y_pred, error, out)


def _forecast(name, y_train, y_test, y_pred, mae, out: Path):
    fig = Poster(TITLES.get(name, f"Прогноз {name}"), f"Рост ВВП США, % в год. Прогноз {name} на тестовом периоде",
                 "arima", (13, 6.4), burst=f"MAE\n{_num(mae)}", burst_at=(12.0, 5.0))
    c, ink = fig.p["c"], fig.p["ink"]
    ax = _axes(fig, top=1.0)
    start = _time(y_test)[0]
    ax.axvspan(start, _time(y_test)[-1], color=c[2], alpha=.2, lw=0, zorder=1)
    fig.line(ax, _time(y_train), y_train.values, ink, lw=2.8, outline=False)
    fig.line(ax, _time(y_test), y_test.values, c[0], lw=3.4, outline=False)
    fig.line(ax, _time(y_pred), y_pred.values, c[STYLE.get(name, 1)], lw=4.4, zorder=6)
    ax.margins(x=.01)
    fig.legend(ax, [(ink, "обучение"), (c[0], "факт на тесте"), (c[STYLE.get(name, 1)], f"прогноз {name}")], dy=.25)
    fig.save(out)


def plot_comparison(y_train, y_test, predictions, out: Path):
    maes = {n: float(np.abs(np.asarray(y_test) - np.asarray(p)).mean()) for n, p in predictions.items()}
    _comparison(y_test, predictions, maes, out)


def _comparison(y_test, predictions, maes, out: Path):
    """Слева ряды на тесте, справа средняя ошибка каждой модели."""
    fig = Poster("Без внешних данных кризис не поймать", "Рост ВВП США на тесте, % в год, и средняя ошибка моделей",
                 "arima", (14, 7.4), note="ARIMAX и SARIMAX получают фактические безработицу, инфляцию и индекс S&P 500, "
                                          "поэтому видят и падение 2020 года, и отскок 2021-го.")
    c, ink = fig.p["c"], fig.p["ink"]
    ax = _axes(fig, top=.8, x=(0, .64))
    t = _time(y_test)
    ax.fill_between(t, 0, y_test.values, color=c[0], alpha=.16, lw=0, zorder=1)
    fig.line(ax, t, y_test.values, c[0], lw=4.2, outline=False)
    shown = [n for n in ("ARIMA", "SARIMA", "AutoARIMA", "ARIMAX", "SARIMAX") if n in predictions]
    for n in shown:
        fig.line(ax, _time(predictions[n]), predictions[n].values, c[STYLE[n]], lw=3.8 if n.endswith("X") else 2.6,
                 outline=n.endswith("X"), zorder=6 if n.endswith("X") else 4)
    fig.legend(ax, [(c[0], "факт")], dy=.25)
    right = fig.ax(x=(.64, 1), left=1.95, right=.95, top=.8, bottom=.6)
    order = sorted(maes, key=maes.get, reverse=True)
    names = {"Naive": "наивный", "Seasonal naive": "сезонный наивный"}
    pos = np.arange(len(order))
    fig.bars(right, pos, [maes[n] for n in order], [fig.p["quiet"] if n in names else c[STYLE[n]] for n in order],
             horizontal=True, width=.6)
    for i, n in enumerate(order):
        fig.value(right, maes[n], i, _num(maes[n]), ha="left", va="center", dx=.16, dy=-.02, size=14)
    right.set(xlim=(0, max(maes.values())), ylim=(-.6, len(order) - .4), xticks=[])
    right.set_yticks(pos, [names.get(n, n) for n in order], fontsize=13)
    fig.label(right, "MAE, меньше лучше", dx=-1.6, dy=.14)
    fig.save(out)


def readme_figures(results: Path = Path("results"), out: Path = Path("assets/figures")) -> None:
    """Графики README. Ряды сняты с графиков исходного отчёта, ошибки взяты из его таблицы."""
    data = pd.read_csv(results / "forecasts_digitized.csv")
    data.index = pd.PeriodIndex(data.pop("date"), freq="M")
    test = data["ARIMA"].notna()
    y_train, y_test = data.loc[~test, "actual"], data.loc[test, "actual"]
    maes = pd.read_csv(results / "metrics_report.csv").set_index("Model")["MAE"].to_dict()
    predictions = {n: data.loc[test, n] for n in data.columns if n != "actual"}
    for name, pred in predictions.items():
        _forecast(name, y_train, y_test, pred, maes[name], out / f"forecast-{name.lower()}.png")
    _comparison(y_test, predictions, maes, out / "comparison-all-models.png")


if __name__ == "__main__":
    readme_figures()
