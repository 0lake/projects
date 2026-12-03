"""Командная строка.

    python -m sephora_reviews prepare --raw data/raw --processed data/processed
    python -m sephora_reviews analyze --processed data/processed --out results
    python -m sephora_reviews figures --results results --out assets/figures
"""
import argparse
from pathlib import Path

from . import figures, pipeline


def main() -> None:
    ap = argparse.ArgumentParser(prog="sephora_reviews")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prepare", help="очистка отзывов и разбор составов")
    p.add_argument("--raw", type=Path, default=Path("data/raw"))
    p.add_argument("--processed", type=Path, default=Path("data/processed"))
    p.add_argument("--clean-csv", type=Path, help="взять уже очищенные отзывы (reviews_clean_v3.csv)")
    a = sub.add_parser("analyze", help="слова-кандидаты, разметка, ингредиенты, PMI")
    a.add_argument("--processed", type=Path, default=Path("data/processed"))
    a.add_argument("--out", type=Path, default=Path("results"))
    a.add_argument("--original-lexicon", type=Path, default=Path("results/r-original/lexicon.csv"))
    a.add_argument("--budget", type=float, help="остановиться через столько секунд, следующий запуск продолжит")
    f = sub.add_parser("figures", help="графики из таблиц results/")
    f.add_argument("--results", type=Path, default=Path("results"))
    f.add_argument("--out", type=Path, default=Path("assets/figures"))
    args = ap.parse_args()

    if args.cmd == "prepare":
        print(pipeline.prepare(args.raw, args.processed, args.clean_csv))
    elif args.cmd == "analyze":
        lex = args.original_lexicon if args.original_lexicon.exists() else None
        s = pipeline.analyze(args.processed, args.out, lex, args.budget)
        if s is None:
            print("не закончено, запустите ещё раз")
        else:
            print(f"значимых ингредиентов: {len(s['significant_q05'])} из {s['ingredients_tested']}")
    else:
        figures.build(args.results, args.out)


if __name__ == "__main__":
    main()
