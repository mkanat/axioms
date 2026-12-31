"""Verify sealed force and interval ballots independently of their producers."""

from __future__ import annotations

import argparse
import json
from contextlib import ExitStack

from .drafts import Continuations
from .intervals import Intervals
from .measures import Author
from .repetition import Repetitions
from .replay import CHOICE_WIDTH, TRIAL_WIDTH, Replay
from .source import Files, same


def recount(files: Files) -> dict[str, int]:
    """Measure all sealed answers against the original paragraphs in order."""
    trials = files.read(files.folder / "trials", stream=True)
    choices = files.read(files.folder / "vary/choices", stream=True)
    author = Author(files)
    repetition = Repetitions()
    intervals = Intervals()
    pos = 0
    for i in range(0, len(trials), TRIAL_WIDTH):
        if i % (4096 * TRIAL_WIDTH) == 0:
            files.checkpoint()
        t = tuple(trials[i : i + TRIAL_WIDTH])
        reference = author.reference(t)
        repetition.count(t, reference)
        if not t[2]:
            v = tuple(choices[pos : pos + CHOICE_WIDTH])
            same("issued order", v[:2], t[:2])
            intervals.count(v, reference)
            pos += CHOICE_WIDTH
    same("interval records", pos, len(choices))
    return {**repetition.check(files.folder), **intervals.check(files.folder / "vary")}


def main() -> None:
    """Close every writing input before independently opening the scoring ledgers."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=("pilot", "dev", "test"))
    parser.add_argument(
        "--phase", choices=("choices", "scores", "both", "drafts"), default="both"
    )
    args = parser.parse_args()
    if args.phase == "drafts":
        with ExitStack() as stack:
            drafts = Continuations(Files(stack, args.name)).run()
        print(json.dumps({"split": args.name, "drafts": drafts}, sort_keys=True))
        return
    if args.phase != "scores":
        with ExitStack() as stack:
            coverage = Replay(Files(stack, args.name)).run()
        print(
            json.dumps({"split": args.name, "choices": coverage}, sort_keys=True),
            flush=True,
        )
    if args.phase != "choices":
        with ExitStack() as stack:
            rows = recount(Files(stack, args.name))
        print(json.dumps({"split": args.name, "scores": rows}, sort_keys=True))


if __name__ == "__main__":
    main()
