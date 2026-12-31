"""Transport the original opening rule to the prepared book index."""

from __future__ import annotations

import argparse
import subprocess
from csv import DictReader
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.books.prepare import BASE
from ai.training.prose.opening.ledger import CODE, DATA
from ai.training.prose.opening.run import compile_cpp, stage

if TYPE_CHECKING:
    from typing import TextIO

HERE = CODE / "books"
DEST = DATA / "books"
RULES = (
    "primary",
    "literal",
    "after",
    "shift",
    "longer",
    "return",
    "all",
    "column",
    "scaled",
)


def prepare(source: Path, out: Path, action: str, split: str) -> None:
    """Use the same executables and two thresholds as in the Wikipedia study."""
    if action == "train":
        stage((source, out), "train", "train", 1, scaled=False)
        return
    for scaled in (False, True):
        if action == "vote":
            for part in ("select", "write"):
                stage((source, out), part, split, 1, scaled=scaled)
        elif action == "combine":
            stage((source, out), "combine", split, 1, scaled=scaled)
        else:
            raise ValueError(action)


def measure(source: Path, out: Path, split: str, work: Path, f: TextIO) -> None:
    """Compare each supplied override with its matched One fallback."""
    program = compile_cpp(CODE.parent / "score.cpp", work)
    header = ""
    for rule in RULES:
        base = "one_col" if rule == "column" else "one"
        args = [program, source, split, base, "file", out / f"{split}.{rule}"]
        start, *rows = subprocess.check_output(args, text=True).splitlines()
        if not header:
            header = start
            print("rule baseline", start, file=f)
        if header != start:
            raise ValueError("Inconsistent score fields")
        for row in rows:
            print(rule, base, row, file=f)


type Columns = dict[str, str]


def table(path: Path) -> list[Columns]:
    """Read the original result tables as printed."""
    with path.open(encoding="ascii") as f:
        return list(DictReader(f, delimiter=" "))


def verify(scores: Path, extra: Path, *, wiki: Path | None) -> None:
    """Check denominators against shared scoring and each prior placement panel."""
    totals = {(x["rule"], x["group"]): x for x in table(scores)}
    rows = {x["panel"]: x for x in table(extra)}
    groups = {
        "all": "all",
        "first": "first_row",
        "later": "later_row",
        "clear": "clear",
    }
    for panel, group in groups.items():
        if rows[panel]["n6"] != totals[("primary", group)]["n6"]:
            raise ValueError(("Wrong number of openings", panel))
    if wiki is None:
        for rule, key in (("all", "frames"), ("return", "returns")):
            count = totals.get((rule, "issued"), {}).get("n6", "0")
            if count != rows["all"][key]:
                raise ValueError(("Different chosen sites", rule))
        return
    previous = {x["panel"]: x for x in table(wiki)}
    for name in rows:
        if any(
            rows[name][a] != previous[name][b]
            for a, b in (
                ("complete", "n"),
                ("available", "any"),
                ("placed", "placed"),
                ("exact", "exact_six"),
            )
        ):
            raise ValueError(("Different physical return", name))
    for left, right in (
        ("proposals", "n"),
        ("right", "placed"),
        ("six", "exact_six"),
    ):
        if rows["all"][left] != previous["first_event"][right]:
            raise ValueError(("Changed first target counts", left))


def score(source: Path, out: Path, split: str, *, wiki: bool) -> None:
    """Publish after reproducing the numbers in the original independent panels."""
    dest = out / "books" if wiki else out
    dest.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=dest) as temporary:
        work = Path(temporary)
        if wiki:
            scores = out / f"{split}.total"
            previous = out / f"{split}.placement"
        else:
            scores = work / f"{split}.total"
            previous = None
            with scores.open("w", encoding="ascii") as f:
                measure(source, out, split, work, f)
        name = f"wiki.{split}" if wiki else split
        extra = work / f"{name}.opportunities"
        program = compile_cpp(HERE / "opportunities.cpp", work)
        with extra.open("wb") as f:
            subprocess.run([program, source, split, out], check=True, stdout=f)
        verify(scores, extra, wiki=previous)
        if not wiki:
            scores.replace(dest / scores.name)
        extra.replace(dest / extra.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("train", "vote", "combine", "score", "wiki"))
    parser.add_argument("split", choices=("train", "dev", "test"))
    args = parser.parse_args()
    if (args.action == "train") != (args.split == "train"):
        parser.error("Use train once, vote and score only on development or test")
    if args.action == "wiki":
        score(ROOT, DATA, args.split, wiki=True)
    elif args.action == "score":
        score(BASE, DEST, args.split, wiki=False)
    else:
        prepare(BASE, DEST, args.action, args.split)
