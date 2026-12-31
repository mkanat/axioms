"""Write complete descriptions or their unseen tails from ordered words."""

from __future__ import annotations

import argparse
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.descriptions.meaning.discover import build, run
from ai.training.descriptions.meaning.prepare import WORK
from ai.training.descriptions.meaning.write.input import (
    DEST,
    observe,
    output,
    prepare,
    prepare_queries,
    source,
)

if TYPE_CHECKING:
    from collections.abc import Iterable

PROGRAMS = ("writer", "compose", "cross")
FOLDERS = dict(zip(PROGRAMS, ("answers", "compose", "cross"), strict=True))


def generate(
    step: str,
    *,
    pilot: bool,
    split: str,
    ratio: int,
    programs: Iterable[str],
) -> None:
    """All programs receive only the vocabulary, examples and visible request."""
    if pilot and split != "dev":
        raise ValueError("Pilot requests are development only")
    if step == "training":
        observe(pilot=pilot)
        return
    training = source(pilot=pilot)
    examples = output(pilot=pilot)
    requests = examples / (split + "." + step)
    for program in programs:
        if program == "compose" and step == "prefix":
            continue
        answers = requests / str(ratio) / FOLDERS[program]
        run(
            build("write/" + program),
            training,
            examples,
            requests,
            answers,
            ratio,
        )


def share(split: str, step: str, ratio: int, rule: str, control: str) -> None:
    """Give the two full answer streams to the independent common audit."""
    if step not in {"prefix", "blank"}:
        raise ValueError(step)
    folder = output(pilot=False) / (split + "." + step) / str(ratio)
    for suffix, label in [("meaning", rule), ("meaning_raw", control)]:
        output_name = f"{split}.{suffix}.{step}.tsv"
        copyfile(folder / (label + ".tsv"), WORK / output_name)


def query(paragraph: str, prefix: str, ratio: int) -> None:
    """Ask one fresh question, with spaces between words and punctuation."""
    training = source(pilot=False)
    examples = output(pilot=False)
    if any(c in paragraph + prefix for c in "\n\t\r"):
        raise ValueError("Only one question at a time")
    with TemporaryDirectory(dir=DEST) as name:
        folder = Path(name)
        requests = [f"0\t{len(prefix.split())}\t{paragraph}\t{prefix}"]
        prepare_queries(training, requests, folder)
        for program, rule in [("writer", "main"), ("cross", "cross")]:
            binary = DEST / program
            if not binary.exists():
                build("write/" + program)
            target = folder / program
            run(binary, training, examples, folder, target, ratio)
            record = (target / (rule + ".tsv")).read_text(encoding="utf-8")
            _, _, status, answer = record.rstrip("\n").split("\t")
            print(program, status, "|", answer)
            evidence = (target / (rule + ".trace")).read_text(encoding="utf-8")
            print(evidence, end="")


def main() -> None:
    """Build examples, generate, or ask about a single paragraph."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("training", "blank", "prefix", "ask"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    parser.add_argument("--ratio", type=int, default=128)
    parser.add_argument("--program", nargs="+", choices=PROGRAMS, default=PROGRAMS)
    parser.add_argument("--reuse", action="store_true")
    parser.add_argument("--paragraph", default="")
    parser.add_argument("--prefix", default="")
    args = parser.parse_args()
    if args.step == "ask":
        query(args.paragraph, args.prefix, args.ratio)
        return
    if args.step != "training" and not args.reuse:
        prepare(args.split, args.step, pilot=args.pilot)
    generate(
        args.step,
        split=args.split,
        ratio=args.ratio,
        pilot=args.pilot,
        programs=args.program,
    )


if __name__ == "__main__":
    main()
