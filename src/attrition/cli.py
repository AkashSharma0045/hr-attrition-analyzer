"""Command line interface: `python -m attrition generate|analyze`."""

import argparse
import sys
from pathlib import Path

import pandas as pd

from . import __version__
from .analyze import full_analysis, to_markdown_report
from .generate import generate_data


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="attrition", description="HR attrition analyzer")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="command", required=True)

    g = sub.add_parser("generate", help="create a synthetic employee CSV")
    g.add_argument("--rows", type=int, default=1000)
    g.add_argument("--seed", type=int, default=42)
    g.add_argument("--out", default="data/employees.csv")

    a = sub.add_parser("analyze", help="analyze an employee CSV")
    a.add_argument("--input", default="data/employees.csv")
    a.add_argument("--out-dir", default="reports")
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "generate":
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        generate_data(args.rows, args.seed).to_csv(out, index=False)
        print(f"Wrote {args.rows} rows to {out}")
        return 0

    path = Path(args.input)
    if not path.exists():
        print(f"Input file not found: {path} (run `generate` first)", file=sys.stderr)
        return 1
    try:
        result = full_analysis(pd.read_csv(path))
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for dim, table in result["tables"].items():
        table.to_csv(out_dir / f"attrition_by_{dim}.csv", index=False)
    report = to_markdown_report(result)
    (out_dir / "report.md").write_text(report, encoding="utf-8")
    print(report)
    print(f"\nSaved report and CSVs to {out_dir}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
