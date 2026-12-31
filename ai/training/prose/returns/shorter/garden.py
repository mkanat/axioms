"""Demonstrate a change in writing when two outside articles differ by one word."""

from __future__ import annotations

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.live.engine import Reader
from ai.training.prose.live.local import local
from ai.training.prose.live.write import explain
from ai.training.prose.returns.shorter.handoff import write
from ai.training.prose.returns.shorter.run import directory


def train(base: Path, returns: int) -> None:
    """Keep the earlier names, source and opening fixed."""
    articles = [
        "The student named Mira lifted a lantern. At the edge of the winter garden, everyone thanked Mira for showing them the way home.",
        "A teacher named Tomas lifted a lamp. Near the winter garden, everyone thanked Tomas for showing them the way home.",
        "Our guide named Noor lifted a torch. Beyond the winter garden, everyone thanked Noor for showing them the way home.",
        # The unchanged frequency condition needs >12,400 positions
        # for Mira to be distinctive even if she is named four times.
        "Rain fell overnight and ran down the empty road.\n" * 1400,
    ]
    if returns < 1:
        articles[1] = articles[1].replace("thanked Tomas", "thanked Mira")
    if returns < 2:
        articles[2] = articles[2].replace("thanked Noor", "thanked Mira")
    files = []
    for i, text in enumerate(articles):
        path = base / f"{i}.txt"
        path.write_text(text, encoding="utf-8")
        files.append(path)
    local(files, base)


def compare(prompt: str, n: int, *, trace: bool = False) -> None:
    """Write without supplying a target, a hint about the return or its length."""
    with TemporaryDirectory(dir=directory(pilot=True)) as temp:
        base = Path(temp)
        train(base, n)
        with Reader(prepared=base) as reader:
            prefix = reader.names.encode(prompt)
            prior = reader.decide(reader.inspect(prefix), "confirmed")
            draft = write(reader, prefix)
            print(f"{n} of 2 outside articles thank their own subject")
            print("Previous six", reader.names.show(prior.reply))
            print("Continuation", reader.names.show(draft.words), f"<{draft.stop}>")
            if trace:
                for step in draft.steps:
                    explanation = explain(reader, step)
                    print(" ", explanation["via"], explanation["taken"])
                    if "decision" in explanation:
                        print(" ", explanation["decision"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", nargs="?", default="Hana Lee")
    parser.add_argument("--returns", choices=[0, 1, 2], type=int)
    parser.add_argument("--trace", action="store_true")
    args = parser.parse_args()
    opening = f"An engineer named {args.name} lifted a lantern. At the edge of the winter garden,"
    print(opening)
    for count in range(3) if args.returns is None else [args.returns]:
        compare(opening, count, trace=args.trace)
