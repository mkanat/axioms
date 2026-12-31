"""Present the same openings alone and independently collect the readers' chosen names."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.initials.reading.alone.verify import parse
from ai.training.initials.reading.packet import FOLDER, RIDES, cases, key

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.initials.collect import Words
    from ai.training.initials.reading.alone.verify import Choice
    from ai.training.initials.reading.packet import Case

PACKETS = 14
WORK = FOLDER / "alone"
SAVED = Path(__file__).with_name("references.tsv")

type Judgments = dict[Words, tuple[Choice, Choice]]


def tag(hint: Words) -> str:
    """Assign a code to the opening alone."""
    return key("hint/" + " ".join(hint))[:20]


def packets(rows: list[Case]) -> Iterator[tuple[str, list[Words]]]:
    """Change both the reader assignment and presentation order between sets."""
    unique = {r.choices["prefer"].left for r in rows}
    if len(set(map(tag, unique))) != len(unique):
        raise ValueError("Display collision")
    for label in RIDES:
        order = sorted(unique, key=lambda h: key("alone/" + label + "/" + tag(h)))
        for i in range(PACKETS):
            code = f"{label}{i:02}"
            tasks = order[i::PACKETS]
            tasks.sort(key=lambda h: key("sequence/" + code + "/" + tag(h)))
            yield code, tasks


def render(hints: list[Words]) -> str:
    """Show no candidate after the opening parenthesis."""
    lines = []
    for i, words in enumerate(hints, 1):
        hint = " ".join(f"[{j}]{w}" for j, w in enumerate(words, 1))
        lines.append(f"{i:03}\t{hint} (\n")
    return "".join(lines)


def present(rows: list[Case], *, gather: bool) -> str:
    """Write each packet or check all assignments and collect the responses."""
    WORK.mkdir(parents=True, exist_ok=True)
    votes = []
    for code, hints in packets(rows):
        path = WORK / (code + ".tsv")
        text = render(hints)
        if not gather:
            path.write_text(text, encoding="utf-8")
            continue
        if path.read_text(encoding="utf-8") != text:
            raise ValueError("Packet changed")
        response = parse(text, path.with_suffix(".ratings").read_text(encoding="utf-8"))
        for i, (h, v) in enumerate(zip(hints, response, strict=True), 1):
            votes.append(f"{code}\t{i:03}\t{tag(h)}\t{v.start}\t{v.spelling}\n")
    return "".join(votes)


def read(rows: list[Case], votes: str) -> Judgments:
    """Match back the judgments by packet, index, and the entire visible text."""
    out: dict[str, dict[Words, Choice]] = {r: {} for r in RIDES}
    lines = iter(votes.splitlines())
    for code, hints in packets(rows):
        local = []
        for i, hint in enumerate(hints, 1):
            name, j, identifier, begin, word = next(lines, "").split("\t")
            if (code, f"{i:03}", tag(hint)) != (name, j, identifier):
                raise ValueError("Changed hint")
            local.append(f"{j}\t{begin}\t{word}\n")
        choices = parse(render(hints), "".join(local))
        out[code[0]].update(zip(hints, choices, strict=True))
    if next(lines, None) is not None:
        raise ValueError("Surplus votes")
    return {k: (out["a"][k], out["b"][k]) for k in out["a"]}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--gather", action="store_true")
    args = cli.parse_args()
    sample = cases("test")
    text = present(sample, gather=args.gather)
    if args.gather:
        print(len(read(sample, text)), "validated")
        if SAVED.exists() and SAVED.read_text(encoding="utf-8") != text:
            raise ValueError("Would replace existing assignments")
        SAVED.write_text(text, encoding="utf-8")
