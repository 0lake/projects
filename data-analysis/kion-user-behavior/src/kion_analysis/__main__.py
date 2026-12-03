"""Командная строка.

    python -m kion_analysis run --data data/task_data.xlsx --out results
    python -m kion_analysis figures --results results --out assets/figures
"""
import argparse
from pathlib import Path

from . import analysis, figures


def main() -> None:
    ap = argparse.ArgumentParser(prog="kion_analysis")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="описательная статистика и все тесты")
    r.add_argument("--data", type=Path, default=Path("data/task_data.xlsx"))
    r.add_argument("--out", type=Path, default=Path("results"))
    f = sub.add_parser("figures", help="графики из таблиц results/")
    f.add_argument("--results", type=Path, default=Path("results"))
    f.add_argument("--out", type=Path, default=Path("assets/figures"))
    args = ap.parse_args()
    if args.cmd == "run":
        s = analysis.run_all(analysis.load(args.data), args.out)
        for t in s["tests"]:
            print(f"№{t['task']} {t['question']}: p = {t['p_value']:.3g}, {t['effect_name']} = {t['effect']:.3f}")
    else:
        figures.build(args.results, args.out)


if __name__ == "__main__":
    main()
