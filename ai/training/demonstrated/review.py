"""Prepare paired, blinded tests of transfer to unseen contexts in English."""

from __future__ import annotations

import argparse
import sys
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.prepare import number
from ai.training.corpus.tatoeba import DEST
from ai.training.demonstrated.alignment import (
    OUT,
    Sentence,
    derive,
    distinct,
    extract,
    load,
    ordered,
)
from ai.training.demonstrated.choice import Context, Positions, context
from ai.training.demonstrated.withheld import withhold

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.demonstrated.alignment import Pair, Text

DIR = OUT / "reading"
RATINGS = Path(__file__).with_name("judgments.tsv")
PARTS = 4


class Display(NamedTuple):
    """Keep the true method out of each displayed comparison."""

    uid: int
    source: Text
    revision: Text
    placement: tuple[int, int]

    def message(self) -> str:
        """Preserve the same folded tokens and punctuation for both readers."""
        return "\t".join((" ".join(self.source), " ".join(self.revision)))

    def key(self) -> str:
        """Tie both opinions to the displayed material."""
        return sha256(self.message().encode()).hexdigest()[:16]


class Comparison(NamedTuple):
    """Keep the same old and proposed words in both contexts."""

    kind: str
    direction: Pair
    any_row: Display
    supported: Display


def populations() -> dict[str, set[Pair]]:
    """Compare coupled derivations, separate ones, unrestricted cuts and original links."""
    train = load("train")
    seed = extract(train.rows, train.direct)
    remaining = withhold(seed, disjoint=True)
    equipped = derive(remaining, 2, "combined")
    separate = derive(remaining, 2, "mass") | derive(remaining, 2)
    arbitrary = derive(remaining, 1, "any")
    unrestricted = arbitrary.keys() - equipped.keys()
    return {
        "coupled": {p for p in equipped.keys() - separate.keys() if distinct(*p)},
        "separate": {p for p in separate if distinct(*p)},
        "arbitrary": {p for p in unrestricted if distinct(*p)},
        "given": {p for p in seed if distinct(*p)},
    }


class Frames:
    """Locate old intervals without reading any development link or partner."""

    def __init__(self, wanted: set[Text]) -> None:
        """Keep 4 to 24 tokens and the first use of each phrase in a row."""
        self.positions = Positions()
        self.used: set[int] = set()
        self.rows: dict[int, Sentence] = {}
        self.available: dict[Text, list[tuple[int, int]]] = defaultdict(list)
        with (DEST / "train.txt").open(encoding="utf-8") as f:
            self.old = {line.strip().casefold() for line in f}
        with (
            (DEST / "dev.ids").open(encoding="utf-8") as ids,
            (DEST / "dev.txt").open(encoding="utf-8") as texts,
            (DEST / "dev.groups").open(encoding="utf-8") as groups,
            (DEST / "dev.owners").open(encoding="utf-8") as names,
        ):
            for uid, raw, group, owner in zip(ids, texts, groups, names, strict=True):
                text = tuple(map(sys.intern, raw.casefold().split()))
                if not 4 <= len(text) <= 24:
                    continue
                self.rows[int(uid)] = Sentence(text, owner.strip(), int(group))
                seen: set[Text] = set()
                for i in range(len(text)):
                    for n in range(1, min(3, len(text) - i) + 1):
                        phrase = text[i : i + n]
                        if phrase in wanted and phrase not in seen:
                            self.available[phrase].append((int(uid), i))
                            seen.add(phrase)

    def select(self, direction: Pair, kind: str) -> Comparison | None:
        """Choose one random use and the one best supported by the proposed positions."""
        x, y = direction
        sample = None
        preferred = None
        salt = repr(direction)
        for uid, i in self.available.get(x, ()):
            row = self.rows[uid]
            if row.group in self.used:
                continue
            revision = row.text[:i] + y + row.text[i + len(x) :]
            if " ".join(revision) in self.old:
                continue
            view = context(row.text, i, len(x))
            held = self.positions.place(Context(view.left, y, view.right))
            likelihood = (int(held.together), held.neighbors)
            appearance = Display(uid, row.text, revision, likelihood)
            tie = number(f"transfer-{salt}-{uid}")
            random_key = (tie, appearance)
            placed_key = (likelihood, tie, appearance)
            if sample is None or random_key > sample:
                sample = random_key
            if preferred is None or placed_key > preferred:
                preferred = placed_key
        if sample is None or preferred is None:
            return None
        self.used.update(self.rows[m.uid].group for m in (sample[-1], preferred[-1]))
        return Comparison(kind, direction, sample[-1], preferred[-1])


def sample() -> Iterator[Comparison]:
    """Match controls by interval sizes and observed frequencies, without reusing a pair."""
    groups = populations()
    print("proposals", {name: len(options) for name, options in groups.items()})
    frames = Frames(
        {a for choices in groups.values() for link in choices for a in link}
    )
    counts = {
        a: frames.positions.uses(a).bit_length()
        for choices in groups.values()
        for pair in choices
        for a in pair
    }
    reserved = set(groups["coupled"])
    controls = {
        kind: [
            (x, y)
            for a, b in sorted(pairs)
            for x, y in ((a, b), (b, a))
            if x in frames.available
        ]
        for kind, pairs in groups.items()
        if kind != "coupled"
    }
    for pair in sorted(groups["coupled"], key=lambda p: number(repr(p))):
        found = None
        for direction in sorted(
            (pair, pair[::-1]), key=lambda p: number("side" + repr(p))
        ):
            found = frames.select(direction, "coupled")
            if found:
                break
        if not found:
            continue
        yield found
        old, new = found.direction

        def proximity(
            candidate: Pair, x: Text = old, y: Text = new
        ) -> tuple[int, int, int]:
            left, right = candidate
            return (
                abs(len(left) - len(x)) + abs(len(right) - len(y)),
                abs(counts[left] - counts[x]) + abs(counts[right] - counts[y]),
                number("control" + repr(candidate)),
            )

        for kind, pool in controls.items():
            for candidate in sorted(pool, key=proximity):
                key = ordered(*candidate)
                if key in reserved:
                    continue
                match = frames.select(candidate, kind)
                if match:
                    reserved.add(key)
                    yield match
                    break
            else:
                raise ValueError("No remaining control")


def export() -> None:
    """Mix methods, contexts and sources before requesting two grades per display."""
    DIR.mkdir(parents=True, exist_ok=True)
    examples = list(sample())
    mixed: dict[str, str] = {}
    with (DIR / "source.tsv").open("w", encoding="utf-8") as output:
        for kind, (x, y), a, b in examples:
            for item in (a, b):
                mixed[item.key()] = item.message()
            print(
                kind,
                " ".join(x),
                " ".join(y),
                a.key(),
                b.key(),
                a.uid,
                b.uid,
                *a.placement,
                *b.placement,
                sep="\t",
                file=output,
            )
    print("evaluated", Counter(k.kind for k in examples), "displays", len(mixed))
    for side in ("a", "b"):
        keys = sorted(mixed, key=lambda k: number(side + k))
        for j in range(PARTS):
            with (DIR / f"{side}{j}.tsv").open("w", encoding="utf-8") as f:
                for code in keys[j::PARTS]:
                    print(code, mixed[code], sep="\t", file=f)


def collect() -> None:
    """Check every assignment and preserve only the hashes and two grades."""
    ratings: dict[str, list[int]] = defaultdict(list)
    for side in ("a", "b"):
        for j in range(PARTS):
            stem = DIR / f"{side}{j}"
            original = stem.with_suffix(".tsv").read_text(encoding="utf-8").splitlines()
            expected = {line.split("\t")[0] for line in original}
            lines = (
                stem.with_suffix(".ratings").read_text(encoding="utf-8").splitlines()
            )
            for line in lines:
                key, grade = line.split()
                if grade not in {"0", "1", "2", "3"}:
                    raise ValueError(f"Invalid grade {grade}")
                expected.remove(key)
                ratings[key].append(int(grade))
            if expected:
                raise ValueError("Unrated item")
    if any(len(v) != 2 for v in ratings.values()):
        raise ValueError("Missing opinion")
    with RATINGS.open("w", encoding="utf-8") as out:
        for key, scores in sorted(ratings.items()):
            print(key, *scores, sep="\t", file=out)


def report() -> None:
    """Compare minimum scores, keeping unchanged context choices in the denominator."""
    scores = {}
    pairs: Counter[tuple[int, int]] = Counter()
    for line in RATINGS.read_text(encoding="utf-8").splitlines():
        key, x, y = line.split()
        pairs[(int(x), int(y))] += 1
        scores[key] = min(int(x), int(y))
    print(
        "scores",
        len(scores),
        sum(n for (x, y), n in pairs.items() if x == y),
        sum(n for (x, y), n in pairs.items() if (x == 3) == (y == 3)),
    )
    groups: dict[str, Counter[str]] = defaultdict(Counter)
    all_keys = set()
    for row in (DIR / "source.tsv").read_text(encoding="utf-8").splitlines():
        kind, _, _, a, b, _, _, before, _, after, _ = row.split("\t")
        all_keys.update((a, b))
        counts = groups[kind]
        counts["rows"] += 1
        counts["changed"] += a != b
        counts["joint_before"] += int(before)
        counts["joint_after"] += int(after)
        counts["won"] += scores[b] == 3 and scores[a] < 3
        counts["lost"] += scores[a] == 3 and scores[b] < 3
        for i, key in enumerate((a, b)):
            counts[f"{i}_{scores[key]}"] += 1
    if all_keys != scores.keys():
        raise ValueError("Grades and displays differ")
    for name, stats in groups.items():
        print(name, dict(sorted(stats.items())))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "collect", "report"])
    task = parser.parse_args()
    {"prepare": export, "collect": collect, "report": report}[task.action]()
