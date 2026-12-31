"""Measure sequential completions on fixed prefixes, including every disagreement."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.corpus.speech.prepare import DEST
from ai.training.dialogue.generate import CONTROL, FIRST, LINKS, SHORT, rows
from ai.training.dialogue.pairs import BASE, CUTS, END
from ai.training.dialogue.references import Training, close, references

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.dialogue.references import Reference, Words

# Each pair compares completions of the very same prefixes.
CONTRASTS = (
    ("front", "local"),
    ("copy", "local"),
    ("echo", "local"),
    ("both", "local"),
    ("add", "local"),
    ("full", "both"),
    ("full", "local"),
    ("full", "copy"),
    ("full", "wrong"),
    ("full", "reverse"),
    ("full", "shifted-full"),
    ("corroborated", "local"),
    ("corroborated", "full"),
    ("corroborated", "wrong-corroborated"),
    ("corroborated", "shifted-corroborated"),
    ("add", "wrong-add"),
    ("add", "transpose"),
    ("add", "shifted-add"),
    ("shifted-add", "local"),
    ("wrong-add", "local"),
    ("transpose", "local"),
    ("raw", "local"),
    ("switch", "local"),
    ("untested", "local"),
    ("other", "local"),
)
HELD = tuple(
    (f"{part}-{a}", f"{part}-{b}")
    for part in ("omit", "matched")
    for a, b in (
        ("add", "local"),
        ("full", "both"),
        ("full", "local"),
        ("corroborated", "local"),
    )
)


def groups(t: Training, p: Reference, k: int) -> list[str]:
    """Use original question, speaker, reply and target attributes for every method."""
    names = ["all", p.chamber, "opening" if k < 6 else "later"]
    y = p.r[k]
    if k < 6:
        names.extend((f"cut{k}", "formula" if p.formula else "other-opening"))
    flags = (
        ("later16", k >= 16),
        ("stop", y == END),
        ("fresh", p.fresh[k]),
        ("rare", p.rare[k]),
        ("repeat", p.overlap),
        ("chair", p.chaired),
        ("new-pair", not p.familiar),
        ("new-respondent", not p.heard),
        ("withheld", p.withheld),
    )
    names.extend(label for label, applies in flags if applies)
    if p.tier == "same":
        names.append("same-debate-respondent")
        if p.rare[k]:
            names.append("same-debate-respondent-rare")
    if y in t.names:
        names.append("surname")
    if k >= 6 and p.clean and y not in t.names:
        names.append("clean")
        if p.rare[k]:
            names.append("clean-rare")
            if not p.familiar:
                names.append("clean-rare-new-pair")
    if p.rare[k] and p.withheld:
        names.append("withheld-rare")
    return names


@dataclass
class Delta:
    """Track gains and losses by source date and respondent."""

    changed: int = 0
    won: int = 0
    lost: int = 0
    day: Counter[str] = field(default_factory=Counter)
    speaker: Counter[str] = field(default_factory=Counter)
    winners: set[str] = field(default_factory=set)

    def record(self, p: Reference, y: str, other: str, gold: str) -> None:
        """Count an exact next word gain once even when the rest soon differs."""
        self.changed += 1
        if y == gold:
            self.won += 1
            self.winners.add(y)
            change = 1
        elif other == gold:
            self.lost += 1
            change = -1
        else:
            return
        self.day[p.date] += change
        self.speaker[p.respondent] += change

    def values(self) -> tuple[int, ...]:
        """Leave out the single most favorable date or respondent."""
        return (
            self.changed,
            self.won,
            self.lost,
            len(self.winners),
            sum(x > 0 for x in self.day.values()),
            sum(x < 0 for x in self.day.values()),
            max(0, *self.day.values()) if self.day else 0,
            max(0, *self.speaker.values()) if self.speaker else 0,
        )


class Example(NamedTuple):
    """One cut and the methods that saw it."""

    pair: Reference
    k: int
    paths: dict[str, Words]
    evidence: dict[str, str]


def predictions(
    split: str, training: Training, *, controls: bool = True
) -> Iterator[Example]:
    """Require a prediction for each eligible cut in the original order."""
    stream = rows(split)
    variants = {
        name: rows(split, name) for name in ("shifted", "omit", "matched") if controls
    }
    for p in references(split, training):
        for k in CUTS:
            if k >= len(p.r):
                break
            values = next(stream)
            key = [str(p.i), str(k)]
            if values[:2] != key:
                raise ValueError("Unmatched prefix")
            methods = dict(zip(SHORT, values[2 : 2 + len(SHORT)], strict=True))
            info = dict(zip(LINKS, values[2 + len(SHORT) : FIRST], strict=True))
            for name, variant in variants.items():
                if name != "shifted" and not p.withheld:
                    continue
                v = next(variant)
                if v[:2] != key:
                    raise ValueError("Unmatched control")
                for method, prediction in zip(CONTROL, v[2:], strict=True):
                    methods[f"{name}-{method}"] = prediction
            if controls and methods["shifted-local"] != methods["local"]:
                raise ValueError("Local changed under training exchange")
            yield Example(
                p, k, {m: tuple(line.split()) for m, line in methods.items()}, info
            )
    if any(next(it, None) is not None for it in (stream, *variants.values())):
        raise ValueError("Unexpected extra rows")


@dataclass
class PathCounts:
    """Score the same fixed target at each horizon with all earlier generated words retained."""

    n: list[int] = field(default_factory=lambda: [0] * 6)
    exact: list[int] = field(default_factory=lambda: [0] * 6)
    at: list[int] = field(default_factory=lambda: [0] * 6)
    rare: list[int] = field(default_factory=lambda: [0] * 6)
    at_rare: list[int] = field(default_factory=lambda: [0] * 6)
    exact_rare: list[int] = field(default_factory=lambda: [0] * 6)

    def record(
        self, output: Words, gold: Words, rare: tuple[bool, ...], steps: int
    ) -> None:
        """Require an actual observed position, counting its stop exactly once."""
        if len(output) != steps and (not output or output[-1] != END):
            raise ValueError("Short generation without a stop")
        if len(output) > steps or END in output[:-1]:
            raise ValueError("Invalid stop")
        streak = True
        for h in range(min(steps, len(gold))):
            hit = h < len(output) and output[h] == gold[h]
            streak = streak and hit
            self.n[h] += 1
            self.exact[h] += streak
            self.at[h] += hit
            if rare[h]:
                self.rare[h] += 1
                self.at_rare[h] += hit
                self.exact_rare[h] += streak


TITLES = (
    "changed",
    "won",
    "lost",
    "different-wins",
    "positive-days",
    "negative-days",
    "best-day",
    "best-speaker",
)


class Scorer:
    """Collect paired scores, freely written paths and provenance audits."""

    def __init__(self, training: Training):
        """Keep integer totals and one training index for every method."""
        self.training = training
        self.index = Index(DEST / "index")
        self.paths: dict[tuple[str, str], PathCounts] = defaultdict(PathCounts)
        self.exposures: Counter[str] = Counter()
        self.hits: dict[str, Counter[str]] = defaultdict(Counter)
        self.deltas: dict[tuple[str, str, str], Delta] = defaultdict(Delta)
        self.triggers: dict[tuple[str, str], Delta] = defaultdict(Delta)

    def accept(self, ex: Example) -> None:
        """Count all cuts before separating special cases."""
        p, k, paths, info = ex
        gold = p.r[k : k + 6]
        rare = p.rare[k : k + 6]
        slices = groups(self.training, p, k)
        self.exposures.update(slices)
        held = [m for m in slices if m.startswith("withheld")]
        for name, path in paths.items():
            steps = 1 if name in {"raw", "switch", "untested"} else 6
            sub = name.startswith(("omit-", "matched-"))
            if not sub:
                self.paths[("all", name)].record(path, gold, rare, steps)
            if held:
                self.paths[("withheld", name)].record(path, gold, rare, steps)
            if path[0] == gold[0]:
                for mask in held if sub else slices:
                    self.hits[mask][name] += 1
        self.compare(ex, slices, held)
        for name, text in info.items():
            if text != "-" and paths[name][0] != paths["local"][0]:
                self.audit(ex, name, text)

    def compare(self, ex: Example, slices: list[str], held: list[str]) -> None:
        """Attribute each direction of a disagreement to the original source date."""
        p, k, paths, _ = ex
        gold = p.r[k]
        for a, b in CONTRASTS:
            if paths[a][0] != paths[b][0]:
                for mask in slices:
                    self.deltas[(mask, a, b)].record(p, paths[a][0], paths[b][0], gold)
        for mask in held:
            for a, b in HELD:
                if paths[a][0] != paths[b][0]:
                    self.deltas[(mask, a, b)].record(p, paths[a][0], paths[b][0], gold)

    def audit(self, ex: Example, name: str, text: str) -> None:
        """Distinguish copying a word, a new alignment and a new local sequence."""
        p, k, paths, _ = ex
        x, y, _, _, _, shared, depth, _, _, joint = text.split()
        if (
            x not in p.q
            or y != paths[name][0]
            or x in p.r[:k]
            or y in p.r[:k]
            or (y in p.q) != (name == "echo")
        ):
            raise ValueError("Inconsistent activation")
        masks = [
            "all",
            "combined" if int(joint) == 0 else "joint",
            "same-slot" if int(shared) else "no-slot",
        ]
        if p.rare[k]:
            masks.append("rare")
        if close(x, y):
            masks.append("close")
        else:
            masks.append("distant")
        if x in self.training.names or y in self.training.names:
            masks.append("name")
        if (
            p.clean
            and k >= 6
            and x not in self.training.names
            and y not in self.training.names
            and p.r[k] not in self.training.names
        ):
            masks.append("clean")
            if not close(x, y):
                masks.append("clean-distant")
        if int(depth) > 0:
            masks.append("position")
        if k >= 6 and not self.index.contains(self.index.encode((*p.r[k - 6 : k], y))):
            masks.append("new-seven")
        if (
            len(paths[name]) == 6
            and END not in paths[name]
            and not self.index.contains(self.index.encode(paths[name]))
        ):
            masks.append("new-six")
        for mask in masks:
            self.triggers[(name, mask)].record(p, y, paths["local"][0], p.r[k])

    def save(self, dest: Path) -> None:
        """Write integer counts, including denominators and the losing direction."""
        with (dest / "paths.tsv").open("w", encoding="utf-8") as out:
            print(
                "group",
                "method",
                "step",
                "cases",
                "exact",
                "at-step",
                "rare",
                "exact-rare",
                "at-step-rare",
                sep="\t",
                file=out,
            )
            for (name, method), stats in sorted(self.paths.items()):
                for h, total in enumerate(stats.n):
                    if total:
                        print(
                            name,
                            method,
                            h + 1,
                            total,
                            stats.exact[h],
                            stats.at[h],
                            stats.rare[h],
                            stats.exact_rare[h],
                            stats.at_rare[h],
                            sep="\t",
                            file=out,
                        )
        with (dest / "paired.tsv").open("w", encoding="utf-8") as out:
            print(
                "group",
                "method",
                "control",
                "cases",
                "correct",
                "control-correct",
                *TITLES,
                sep="\t",
                file=out,
            )
            for mask, n in sorted(self.exposures.items()):
                pairs = CONTRASTS + HELD if mask.startswith("withheld") else CONTRASTS
                for a, b in pairs:
                    aa = self.hits[mask][a]
                    bb = self.hits[mask][b]
                    delta = self.deltas[(mask, a, b)]
                    if aa - bb != delta.won - delta.lost:
                        raise ValueError("Pair totals disagree")
                    print(mask, a, b, n, aa, bb, *delta.values(), sep="\t", file=out)
        with (dest / "activations.tsv").open("w", encoding="utf-8") as out:
            print("method", "group", *TITLES, sep="\t", file=out)
            for (name, mask), delta in sorted(self.triggers.items()):
                print(name, mask, *delta.values(), sep="\t", file=out)


def measure(split: str) -> None:
    """Score a completed split, retaining references in the ignored workspace."""
    dest = BASE / split
    dest.mkdir(exist_ok=True)
    study = Scorer(Training.load())
    for item in predictions(split, study.training):
        study.accept(item)
    study.save(dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    measure(parser.parse_args().split)
