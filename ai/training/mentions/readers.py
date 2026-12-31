"""A separate, descriptive reading check after sealing both prediction tasks."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.mentions.edges import METHODS, Observed, labelled, omitted
from ai.training.mentions.paired import transfer
from ai.training.mentions.prepare import OUT

if TYPE_CHECKING:
    from ai.training.mentions.edges import Label

WINDOW = 12
RULES = ("Capital", "RawCase", "Lead", "SharedCase")
type Rating = tuple[int, int, int]


class Item(NamedTuple):
    """The key and context are public to readers. Keep the source and group hidden."""

    kind: str
    q: Label

    @property
    def key(self) -> str:
        """Assign an opaque short ID unrelated to the spelling and answer."""
        return rank(self.q)[:8]

    def display(self) -> str:
        """Assign numbers to visible words relative to the anchor, including punctuation."""
        i = self.q.anchor
        tokens = self.q.source
        around = range(max(0, i - WINDOW), min(len(tokens), i + WINDOW + 1))
        words = [
            f"({j - i:+d}){tokens[j]}" if i != j else f"[0]{tokens[j]}" for j in around
        ]
        return self.key + "\t" + " ".join(words) + "\n"


def rank(q: Label) -> str:
    """Order examples by a new hash on row and position."""
    return hashlib.sha256(f"reading/{q.row}/{q.anchor}".encode()).hexdigest()


def cases(split: str, obs: Observed) -> list[Item]:
    """Use a general sample, three disagreement panels and 24 transfer pairs."""
    flags = omitted(split)
    links = sorted(
        (q for q in labelled(split, flags) if not (q.repeated or obs.reused(q))),
        key=rank,
    )
    counts = Counter[str]()
    pages: set[int] = set()
    picked: list[Item] = []
    for q in links:
        if q.page in pages:
            continue
        kind = "sample"
        if counts[kind] >= 80:
            votes = obs.guesses_at(q.key + q.anchor)
            case = votes[METHODS.index("Capital")]
            shared = votes[METHODS.index("SharedCase")]
            if case == shared:
                continue
            kind = (
                "case"
                if case == q.actual
                else "shared"
                if shared == q.actual
                else "neither"
            )
            if counts[kind] >= 24:
                continue
        counts[kind] += 1
        pages.add(q.page)
        picked.append(Item(kind, q))
        if len(picked) == 152:
            break
    for a, b in sorted(transfer(split, links, obs, flags), key=lambda p: rank(p[0])):
        if a.page in pages or b.page in pages:
            continue
        pages.update([a.page, b.page])
        picked.extend([Item("linked", a), Item("copy", b)])
        if len(picked) == 200:
            break
    if len(pages) != 200 or len({a.key for a in picked}) != 200:
        raise ValueError("Incomplete sample")
    return picked


def present(split: str, selected: list[Item]) -> None:
    """Show readers identical windows in different orders."""
    for letter in ("a", "b"):
        hidden = sorted(
            selected,
            key=lambda item, letter=letter: hashlib.sha256(
                (letter + item.key).encode()
            ).digest(),
        )
        (OUT / split / f"windows-{letter}.txt").write_text(
            "".join(item.display() for item in hidden), encoding="utf-8"
        )


def read(path: Path, selected: list[Item]) -> dict[str, Rating]:
    """Require one in-window judgment and uncertainty flag per case."""
    lookup = {item.key: item.q for item in selected}
    ratings = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        key, left, right, flag = line.split()
        q = lookup[key]
        a, b, f = int(left), int(right), int(flag)
        if (
            key in ratings
            or f not in {0, 1}
            or not 0 <= a <= min(WINDOW, q.anchor)
            or not 0 <= b <= min(WINDOW, len(q.source) - 1 - q.anchor)
        ):
            raise ValueError(f"Invalid reading {key}")
        ratings[key] = a, b, f
    if lookup.keys() != ratings.keys():
        raise ValueError("Wrong set of questions")
    return ratings


def score(obs: Observed, selected: list[Item], paths: list[Path]) -> None:
    """Compare each reference or prediction to one or both readers."""
    first, second = [read(p, selected) for p in paths]
    print("panel n agree confident_agree")
    print("rule first second both confident_both")
    paired: Counter[tuple[str, ...]] = Counter()
    for kind in dict.fromkeys(i.kind for i in selected):
        counts: Counter[str] = Counter()
        for item in selected:
            if item.kind != kind:
                continue
            q = item.q
            a, b = first[item.key], second[item.key]
            agree = a[:2] == b[:2]
            certain = not (a[2] or b[2])
            counts["n"] += 1
            counts["agree"] += agree
            counts["sure"] += agree and certain
            votes = dict(zip(METHODS, obs.guesses_at(q.key + q.anchor), strict=True))
            votes["extent"] = q.actual
            for name in ("extent", *RULES):
                exact = votes[name] == a[:2] == b[:2]
                counts[name + "a"] += votes[name] == a[:2]
                counts[name + "b"] += votes[name] == b[:2]
                counts[name + "both"] += exact
                counts[name + "sure"] += exact and certain
                if name == "extent" and kind in {"linked", "copy"} and exact:
                    paired[q.phrase] += 1
        print(kind, counts["n"], counts["agree"], counts["sure"])
        for method in ("extent", *RULES):
            print(method, *(counts[method + x] for x in ("a", "b", "both", "sure")))
    print(
        "both readers endorsed both extents of pair",
        sum(n == 2 for n in paired.values()),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--ratings", nargs=2, type=Path)
    args = parser.parse_args()
    observed = Observed(OUT / args.split)
    panel = cases(args.split, observed)
    if args.ratings:
        score(observed, panel, args.ratings)
    else:
        present(args.split, panel)
