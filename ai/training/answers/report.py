"""Check author panels and complete country answers after predictions are recorded."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from hashlib import sha256
from typing import TYPE_CHECKING, NamedTuple, TypedDict

from ai.training.answers.study import (
    DEVELOPMENT,
    HERE,
    PLACES,
    REASONS,
    path,
    questions,
)

if TYPE_CHECKING:
    from pathlib import Path


class Item(NamedTuple):
    """A city, its comparison country, prominence and independent source."""

    city: str
    country: str
    kind: str
    source: str


class Prediction(TypedDict):
    """The two texts joined into a complete response."""

    text: str
    answer: str
    ties: int


class Output(TypedDict):
    """Keys common to all prediction files."""

    prompt: str
    echo: str
    lookup: str
    origins: dict[str, int]
    routes: dict[str, dict[str, int]]
    choices: dict[str, Prediction]


def references() -> list[Item]:
    """Require two different cities per country, in the indicated order."""
    refs: list[Item] = []
    for name in PLACES:
        for line in (HERE / f"{name}.tsv").read_text(encoding="utf-8").splitlines():
            city, country, kind, url = line.split("\t")
            if not url.startswith("https://") or "wikipedia" in url:
                raise ValueError(url)
            refs.append(Item(city, country, kind, url))
    if [f"Where is {r.city}?" for r in refs] != list(questions("places")):
        raise ValueError("City file and references differ")
    if len(refs) != 100 or len({r.city.casefold() for r in refs}) != 100:
        raise ValueError("Expected 100 distinct cities")
    if len({r.country for r in refs}) != 50:
        raise ValueError("Expected 50 distinct countries")
    for a, b in zip(refs[::2], refs[1::2], strict=True):
        if a.country != b.country or (a.kind, b.kind) != ("known", "other"):
            raise ValueError("Expected two cities per country")
    return refs


def actions() -> None:
    """Check that every authored interval meets the specified constraints."""
    used: set[str] = set(DEVELOPMENT.split())
    for block in REASONS:
        lines = (HERE / f"{block}.txt").read_text(encoding="utf-8").splitlines()
        if len(lines) != 20:
            raise ValueError("Expected 20 prompts per author")
        for i, text in enumerate(lines):
            prefix = "Why didn't you "
            if not text.startswith(prefix) or not text.endswith("?"):
                raise ValueError(text)
            words = text[len(prefix) : -1].casefold().split()
            if (
                not all(w.isalpha() for w in words)
                or not block[0] <= words[0][0] <= block[1]
            ):
                raise ValueError(text)
            if (
                words[0] in used
                or not 1 <= len(words) <= 5
                or (len(words) == 1) != (i < 10)
            ):
                raise ValueError(text)
            used.add(words[0])


def read(file: Path, panel: str) -> list[Output]:
    """Check prompts independently and print a digest of the entire run."""
    rows = [json.loads(line) for line in file.read_text(encoding="utf-8").splitlines()]
    if [r["prompt"] for r in rows] != list(questions(panel)):
        raise ValueError("Prompts differ from predictions")
    print(file.name, sha256(file.read_bytes()).hexdigest())
    return rows


def correct(item: Item, response: str) -> bool:
    """Compare whole answers, allowing one leading article on the country."""
    return response.casefold() in {
        f"{item.city} is in {lead}{item.country}.".casefold() for lead in ("", "the ")
    }


def answer(row: Output, rule: str) -> str:
    """Missing proposals count as empty responses."""
    return row["choices"][rule]["answer"] if rule in row["choices"] else ""


def table(rows: list[Output], items: list[Item], main: str) -> None:
    """Include all cases in every count. Compare gains and losses within prompt."""
    names = sorted({name for row in rows for name in row["choices"]})
    outcomes = {
        name: [
            correct(item, answer(row, name))
            for row, item in zip(rows, items, strict=True)
        ]
        for name in names
    }
    for name, values in outcomes.items():
        difference = Counter(zip(values, outcomes[main], strict=True))
        paired: list[str | int] = []
        if items[0].kind:
            both = sum(a and b for a, b in zip(values[::2], values[1::2], strict=True))
            paired = [sum(values[::2]), sum(values[1::2]), "both", both]
        print(
            name,
            sum(name in row["choices"] for row in rows),
            "answered",
            sum(values),
            "right",
            *paired,
            "gain",
            difference[(True, False)],
            "loss",
            difference[(False, True)],
            "changed",
            sum(answer(row, name) != answer(row, main) for row in rows),
        )


def main() -> None:
    """Report the four fresh city conditions or the original pilot."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--development", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    if args.development:
        label = "capitals"
        items = [
            Item(city, country, "", "")
            for country, city in (
                s.split("\t")
                for s in (HERE.parent / "facts/probes.tsv")
                .read_text(encoding="utf-8")
                .splitlines()
            )
        ]
    else:
        label = "places"
        actions()
        items = references()
    for mode in ("main", "wide", "indirect", "small"):
        if mode == "small" and args.development:
            continue
        source = path(
            label,
            small=mode == "small",
            indirect=mode == "indirect",
            wide=mode == "wide",
        )
        rows = read(source, label)
        primary = "through" if mode == "indirect" else "combined"
        table(rows, items, primary)
        if args.details:
            for ref, row in zip(items, rows, strict=True):
                print(ref.city, ref.country, answer(row, primary), ref.source, sep="\t")


if __name__ == "__main__":
    main()
