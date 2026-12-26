"""Run one collection: `python -m truerole.engine.jobs`. Owner: Dev 1."""

import argparse
import logging
import sys
from pathlib import Path

from truerole.engine.jobs.companies import load_companies
from truerole.engine.jobs.files import FileSink
from truerole.engine.jobs.runner import COLLECTORS, run

DEFAULT_OUT = Path("data/collected")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m truerole.engine.jobs")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="folder for run results")
    parser.add_argument("--board", action="append", help="collect only this board; repeatable")
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)

    companies = load_companies()
    if args.board:
        unknown = sorted(set(args.board) - {c.board for c in companies})
        if unknown:
            parser.error(f"not in the company list: {', '.join(unknown)}")
        companies = [c for c in companies if c.board in args.board]

    sink = FileSink(args.out)
    results = run(companies, {key: cls() for key, cls in COLLECTORS.items()}, sink)
    sink.write_summary(results)

    failed = sum(not r.ok for r in results)
    total = sum(r.count or 0 for r in results)
    kept = sum(r.kept or 0 for r in results)
    print(
        f"kept {kept} of {total} listings from {len(results) - failed} boards, "
        f"{failed} failed: {sink.folder}"
    )
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
