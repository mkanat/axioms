"""Continue an account of a subject from another paragraph and a supplied Simple prefix."""

from __future__ import annotations

import argparse
import subprocess
import sys
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import tokenize
from ai.training.simple.write.prepare import WORK
from ai.training.simple.write.run import DICTIONARY, compile_writer, selection

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator


def prompts(lines: Iterable[str], *, ready: bool) -> Iterator[str]:
    """Keep the two rows separate and supply no target length."""
    for line in lines:
        row = line.rstrip("\r\n").split("\t")
        if len(row) != 2 or not row[0].strip():
            raise ValueError(
                "Supply one ordinary paragraph, a tab and an optional Simple prefix"
            )
        yield (
            "\t".join((text if ready else tokenize(text)).casefold() for text in row)
            + "\n"
        )


def main() -> None:
    """Load the training rows once and give each supplied input a fresh draft."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source", help="ordinary passage, omit to stream tab-separated pairs on stdin"
    )
    parser.add_argument(
        "--prefix", default="", help="optional opening of the Simple passage"
    )
    parser.add_argument(
        "--tokenized",
        action="store_true",
        help="input already uses the study tokenizer",
    )
    parser.add_argument(
        "--pilot", action="store_true", help="use the uncalibrated pilot decisions"
    )
    parser.add_argument(
        "--no-lexicon",
        action="store_true",
        help="use the paired text alone without preparing the exchange study",
    )
    args = parser.parse_args()
    if not args.source and args.prefix:
        parser.error("--prefix requires --source")
    stream = [args.source + "\t" + args.prefix] if args.source else sys.stdin
    cmd = [
        compile_writer(),
        WORK / "ordinary.pairs",
        "-" if args.no_lexicon else DICTIONARY,
        *selection(pilot=args.pilot),
        "live",
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE, text=True) as writer:
        if writer.stdin is None:
            raise RuntimeError("Missing input")
        with writer.stdin as pipe:
            for p in prompts(stream, ready=args.tokenized):
                pipe.write(p)
                pipe.flush()
        code = writer.wait()
    if code:
        raise SystemExit(code)


if __name__ == "__main__":
    main()
