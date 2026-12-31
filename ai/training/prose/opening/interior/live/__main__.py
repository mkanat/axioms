"""Complete paragraph openings using the interval and reciprocal comparisons."""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from contextlib import ExitStack
from pathlib import Path

from ai.training.prose.opening.interior.live.reader import RULES, Interior
from ai.training.prose.opening.interior.live.rollout.step import MODES, generate
from ai.training.prose.opening.interior.live.view import CACHE, custom, trained

OPTIONS = ("one", "one_col", "opening", "opening_col", *RULES)


def parse() -> argparse.Namespace:
    """Take quoted inputs or read a sequence of separate openings, one per line."""
    parser = argparse.ArgumentParser(description=__doc__)
    sources = parser.add_mutually_exclusive_group()
    sources.add_argument(
        "--pilot", action="store_true", help="use the small Wikipedia training run"
    )
    sources.add_argument(
        "--training",
        type=Path,
        action="append",
        help="repeat with one UTF-8 text file per document",
    )
    parser.add_argument(
        "--rule",
        choices=OPTIONS,
        action="append",
        help="repeat for side-by-side replies, default common",
    )
    parser.add_argument(
        "--stride",
        choices=MODES,
        default="6",
        help="positions to commit before reconsidering, or use shared support",
    )
    parser.add_argument(
        "--limit", type=int, default=6, help="maximum new positions including End"
    )
    parser.add_argument(
        "--trace", action="store_true", help="show both sources when present"
    )
    parser.add_argument("--json", action="store_true", help="one JSON object per reply")
    parser.add_argument("prefix", nargs="*")
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("Positive limit required")
    if not args.stride.isdigit() and (
        not args.rule or any(r not in {"prefix", "pair"} for r in args.rule)
    ):
        parser.error("Variable strides require --rule prefix or --rule pair")
    return args


def run(reader: Interior, args: argparse.Namespace) -> None:
    """Each input starts afresh, even when several proposals are requested."""
    for line in args.prefix or sys.stdin:
        prompt = reader.names.encode(line)
        if not prompt:
            raise ValueError("Give a nonempty paragraph opening")
        for rule in args.rule or ("common",):
            draft = generate(reader, prompt, rule, args.stride, args.limit)
            trace = [reader.trace(s) for s in draft.steps] if args.trace else []
            reader.other.clear()
            before = reader.names.show(prompt)
            after = reader.names.show(draft.words)
            if args.json:
                print(
                    json.dumps(
                        {
                            "prefix": before,
                            "rule": rule,
                            "continuation": after,
                            "stop": draft.stop,
                            "stride": int(args.stride)
                            if args.stride.isdigit()
                            else args.stride,
                            "trace": trace,
                        },
                        ensure_ascii=False,
                    ),
                    flush=True,
                )
            else:
                print(f"{rule}  {before} | {after}  [{draft.stop}]")
                for step in trace:
                    for key, value in step.items():
                        print("   " if key == "cut" else "     ", key, value)
                sys.stdout.flush()


def main() -> None:
    """Keep trained caches private and dispose of temporary local documents."""
    args = parse()
    with ExitStack() as stack:
        if args.training:
            CACHE.mkdir(parents=True, exist_ok=True)
            folder = Path(stack.enter_context(tempfile.TemporaryDirectory(dir=CACHE)))
            custom(args.training, folder)
        else:
            folder = trained(pilot=args.pilot)
        reader = stack.enter_context(Interior(folder, trace=args.trace))
        run(reader, args)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, FileNotFoundError) as exc:
        sys.exit(f"{exc}\nSee ai/training/prose/opening/interior/live/README.md")
