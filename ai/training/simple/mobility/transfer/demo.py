"""Try a tokenized opening or a pair of offered placements using the saved training files."""

from __future__ import annotations

import argparse
import subprocess
from bisect import bisect_left, bisect_right
from contextlib import ExitStack
from mmap import ACCESS_READ, mmap
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import NamedTuple

from ai.training.simple.mobility.transfer import run
from ai.training.simple.mobility.transfer.records import (
    MISSING,
    follow,
    receipts,
    words,
)
from ai.training.simple.mobility.transfer.within import Exercise, read

TRIALS = {"repeat": 1, "terminal": 2, "columns": 4, "third": 9}
LEVELS = ("literal", "first", "second", "third")
RULES = ("Y_any", "first", "second", "third", "reverse", "unpaired")
type Lines = dict[str, tuple[str, ...]]


class Continuation(NamedTuple):
    """Separate the original donor votes from later constructions."""

    width: int
    evidence: str
    original: Lines
    constructed: Lines


class Choice(NamedTuple):
    """Signed support for the supplied order and the exchanged order."""

    decisions: dict[str, int]
    joint: int


def program(root: Path, name: str) -> Path:
    """Use a current, locally built study executable."""
    path = root / name
    includes = {
        "writer": ("choose",),
        "refine": ("choose", "signed", "refine"),
        "construct": ("choose", "signed", "refine", "construct"),
        "assign": ("signed", "assign"),
    }
    inputs = [
        run.HERE / f"{name}.cpp",
        run.HERE / "positions.hpp",
        *(run.HERE / f"{stem}.hpp" for stem in includes[name]),
    ]
    if not path.is_file() or any(
        i.stat().st_mtime_ns > path.stat().st_mtime_ns for i in inputs
    ):
        return run.compile_tool(root, name)
    return path


def describe(root: Path, side: str, names: list[str], info: dict[str, int]) -> str:
    """Describe the nominated exchange even when its majority test failed."""
    i = info["link"]
    if i == MISSING:
        return "No exchange qualified."
    _, level, _, *parts = next(
        p for j, p in enumerate(read(root / "pairs", 9)) if j == i
    )
    x, y = (parts[:3], parts[3:]) if side == "simple" else (parts[3:], parts[:3])
    proposed = " ".join(names[v] for v in x if v)
    prompt = " ".join(names[v] for v in y if v)
    verdict = "Accepted" if info["backed"] else "Rejected"
    return f"{verdict} {proposed!r} for {prompt!r}, discovered in round {level}. The next Mass has {info['support']} of {info['n']} votes."


def decode(names: list[str], sequence: tuple[int, ...]) -> tuple[str, ...]:
    """Print the first End only."""
    n = sequence.index(0) + 1 if 0 in sequence else len(sequence)
    return tuple(names[j] for j in sequence[:n])


def continuation(root: Path, side: str, prefix: str) -> Continuation:
    """Give the writer one visible opening and no reference word."""
    visible = prefix.split()
    if not visible:
        raise ValueError("Supply a nonempty opening with spaces between tokens")
    with TemporaryDirectory(dir=root) as tmp:
        folder = Path(tmp)
        (folder / f"prompt.{side}.txt").write_text(
            " ".join(visible) + "\n", encoding="utf-8"
        )
        run.encode(
            run.vocabulary(root), folder / f"prompt.{side}.txt", folder / "given"
        )
        subprocess.run(
            [program(root, "writer"), root, folder / "given", side, folder / "answers"],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        for name in ("refine", "construct"):
            subprocess.run(
                [program(root, name), root, folder, side],
                check=True,
                stdout=subprocess.DEVNULL,
            )
        final = next(r for i, r in enumerate(receipts(folder), 1) if i == len(visible))
        names = words(root)
        original = {
            method: tuple(follow(root, side, names, final.positions[method]))
            for method in LEVELS
        }
        constructed: Lines = {}
        for row in read(folder / "constructed", 90):
            if row[0] == len(visible):
                for method, trial in TRIALS.items():
                    begin = 6 + 6 * trial
                    constructed[method] = decode(names, row[begin : begin + 6])
        return Continuation(
            final.fields["width"],
            describe(root, side, names, final.fields),
            original,
            constructed,
        )


def count_occurrences(root: Path, z: tuple[int, int]) -> tuple[int, int]:
    """Recover how often each offered word appears in both training collections."""
    totals = [0, 0]
    for side in run.EDITIONS:
        with ExitStack() as stack:

            def view(ext: str, edition: str = side) -> memoryview:
                f = stack.enter_context((root / f"{edition}.{ext}").open("rb"))
                buf = stack.enter_context(mmap(f.fileno(), 0, access=ACCESS_READ))
                return stack.enter_context(memoryview(buf).cast("I"))

            text = view("text")
            locations = view("index")
            for j, w in enumerate(z):
                totals[j] += bisect_right(
                    locations, w, key=text.__getitem__
                ) - bisect_left(locations, w, key=text.__getitem__)
    return totals[0], totals[1]


def encode_question(
    root: Path, side: str, pair: tuple[str, str, str, str], offset: int
) -> tuple[int, ...]:
    """Require exactly the signed task's eligibility restrictions on spellings."""
    a, b, c, d = pair
    labels = run.vocabulary(root)
    try:
        y1, y2 = (tuple(labels[w] for w in x.casefold().split()) for x in (a, b))
        z = (labels[c.casefold()], labels[d.casefold()])
    except KeyError as e:
        raise ValueError(f"Unknown training word {e.args[0]!r}") from e
    if y1 == y2 or not 1 <= len(y1) == len(y2) <= 3:
        raise ValueError("Give two different dictionary origins of the same width")
    if (
        z[0] == z[1]
        or not (c.casefold().isalpha() and d.casefold().isalpha())
        or set(y1 + y2).intersection(z)
    ):
        raise ValueError("Use two different alphabetic words outside the two origins")
    counts = count_occurrences(root, z)
    if min(counts) < 8 or counts[0].bit_length() != counts[1].bit_length():
        raise ValueError(
            f"Occurrence counts {counts} need the same power-of-two band and at least eight each"
        )
    position = 6 if side == "simple" else 3
    allowed = {p[position : position + 3] for p in read(root / "pairs", 9) if not p[0]}
    origins = [x + (0,) * (3 - len(x)) for x in (y1, y2)]
    if any(x not in allowed for x in origins):
        raise ValueError("A proposed origin has no published partner")
    if not 1 <= abs(offset) <= 3:
        raise ValueError("Use signed distances from one to three")
    return (*origins[0], *origins[1], *z, offset - 1 if offset > 0 else 3 - offset)


def choice(
    root: Path, side: str, offset: int, pair: tuple[str, str, str, str]
) -> Choice:
    """Read the supplied order as one possible assignment."""
    question = encode_question(root, side, pair, offset)
    with TemporaryDirectory(dir=root) as tmp:
        folder = Path(tmp)
        (folder / "q").write_bytes(run.integers(question))
        result = subprocess.run(
            [program(root, "assign"), root, folder / "q", side, folder / "c"],
            check=False,
            capture_output=True,
            text=True,
        )
        if result.returncode:
            if "known Y assignment" in result.stderr:
                raise ValueError(
                    "At least one of the four positions is already known in training"
                )
            raise RuntimeError(result.stderr)
        flags = next(read(folder / "c", 6))
    test = Exercise(question, (0, 0, 0), flags)
    decisions = {name: test.decide(name) for name in RULES}
    return Choice(decisions, decisions["Y_any"] or decisions["third"])


def display(value: Continuation) -> None:
    """Make a missing vote and a missing tie explicit."""
    print(f"Widest literal ending has {value.width} positions.")
    print(value.evidence)
    for name, reply in value.original.items():
        print(f"{name:>12}  {' '.join(reply) if reply else '[no vote]'}")
    if value.constructed:
        print("Repeated construction on a literal tie")
        for name, reply in value.constructed.items():
            print(f"{name:>12}  {' '.join(reply)}")
    else:
        print("No eligible tie for repeated construction.")


def display_choice(result: Choice, pair: tuple[str, str, str, str]) -> None:
    """Display all signed alternatives including undecided assignments."""
    a, b, c, d = pair
    labels = {
        1: f"{a} → {c}, {b} → {d}",
        -1: f"{a} → {d}, {b} → {c}",
        0: "unresolved",
    }
    for name, code in result.decisions.items():
        print(f"{name:>12}  {labels[code]}")
    print(f"  Y_then_X    {labels[result.joint]}")


def main() -> None:
    """Run the same fixed procedures with manually supplied visible inputs."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--side", choices=run.EDITIONS, default="simple")
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("continue").add_argument("prefix")
    assign = sub.add_parser("choose")
    assign.add_argument("offset", type=int)
    assign.add_argument("words", nargs=4, metavar=("Y1", "Y2", "word1", "word2"))
    args = parser.parse_args()
    if not (run.OUT / "strong").is_file():
        parser.error("First build the training index and the exchange tables")
    print(
        "Unverified suggestions from observed positions. They may be false or incoherent."
    )
    try:
        if args.action == "continue":
            display(continuation(run.OUT, args.side, args.prefix))
        else:
            a, b, c, d = args.words
            display_choice(
                choice(run.OUT, args.side, args.offset, (a, b, c, d)), (a, b, c, d)
            )
    except ValueError as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
