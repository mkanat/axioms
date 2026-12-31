"""Assess both city names, swapping the interval evidence and role evidence."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

from ai.training.facts.contrast.run import FILES, SOURCES, path, places

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.facts.contrast.run import Place, Predictions

type Reply = tuple[list[str], list[str]]
ORIGINAL = (
    "direct",
    "discovered",
    "combined",
    "combined_asymmetric",
    "presence",
    "role_presence",
    "intervals",
    "distance",
    "reverse",
    "one_interval",
    "matches",
    "transfer",
    "asymmetric",
    "role",
    "separate",
)


def labels() -> Iterator[tuple[str, str, str]]:
    """Use the original labels, retaining variants and requiring separate sources."""
    for folder, size in FILES:
        data = (folder / "answers.tsv").read_text(encoding="utf-8").splitlines()
        if len(data) != 4 * size:
            raise ValueError("Unexpected size of reference file")
        for line in data[-size:]:
            family, name, a, b, u, v = line.split("\t")
            if family not in {"cities", "countries"} or not a or not b or a == b:
                raise ValueError(f"Invalid label for {name}")
            if u == v or not all(x.startswith("https://") for x in (u, v)):
                raise ValueError(f"Missing reference for {name}")
            yield name, a, b


def alternatives(a: Predictions, b: Predictions) -> dict[str, Reply]:
    """Hold either set of intervals or either role cue fixed across questions."""
    results = {k: (a[k], b[k]) for k in a}
    for name in ("role", "separate"):
        swap = "other_" + name
        results[name + "/swap_intervals"] = b[swap], a[swap]
        results[name + "/capital_intervals"] = a[name], a[swap]
        results[name + "/largest_intervals"] = b[swap], b[name]
        results[name + "/capital_cue"] = a[name], b[swap]
        results[name + "/largest_cue"] = a[swap], b[name]
    return results


class Case(NamedTuple):
    """Two different prompts, the two answers and all competing selections."""

    place: Place
    capital: str
    largest: str
    choices: dict[str, Reply]

    def unsupported(self) -> bool:
        """Require both exact-order methods to abstain on both requests."""
        return not any(self.choices["direct"] + self.choices["discovered"])

    def both(self, rule: str) -> bool:
        """Require the right unique result for both questions."""
        return self.choices[rule] == ([self.capital], [self.largest])


def cases(source: str, *, article: bool) -> list[Case]:
    """Validate every saved row and the unaltered transfer fallback."""
    rows = path(source, article=article).read_text(encoding="utf-8").splitlines()
    result = []
    for place, ref, line in zip(places(), labels(), rows, strict=True):
        name, a, b = json.loads(line)
        x, capital, largest = ref
        if x != name or x != place.name or a.keys() != b.keys():
            raise ValueError("Mismatched prompts, references, or methods")
        for side in (a, b):
            if any(words != sorted(set(words)) for words in side.values()):
                raise ValueError("Unsorted or repeated tied answer")
            fallback = side["direct"] or side["discovered"] or side["transfer"]
            if side["combined"] != fallback:
                raise ValueError("Inconsistent fallback order")
        result.append(Case(place, capital, largest, alternatives(a, b)))
    return result


def credit(wanted: str, choices: list[str]) -> Fraction:
    """Keep the earlier exact spelling test and uniform tie credit."""
    return Fraction(1, len(choices)) if wanted in choices else Fraction()


def tally(
    rows: list[Case], rule: str, *, baseline: str = "transfer"
) -> dict[str, Fraction]:
    """Retain errors, ambiguous answers, repeated names and rolled-back gains."""
    result: dict[str, Fraction] = defaultdict(Fraction)
    for trial in rows:
        first, second = trial.choices[rule]
        for key, choices, expected, other in (
            ("capital", first, trial.capital, trial.largest),
            ("largest", second, trial.largest, trial.capital),
        ):
            result[key] += credit(expected, choices)
            result["crossed"] += credit(other, choices)
            result["ties"] += len(choices) > 1
            result["blank"] += not choices
        both = trial.both(rule)
        basic = trial.both(baseline)
        result["both"] += both
        result["gain"] += both and not basic
        result["loss"] += basic and not both
        result["flipped"] += first == [trial.largest] and second == [trial.capital]
        result["same"] += bool(first) and first == second
        result["joint"] += bool(first and second)
    return result


def report(rows: list[Case], title: str) -> None:
    """Show comparisons over the same complete cohort or explicitly marked slice."""
    print(title, len(rows), "subjects")
    if not rows:
        return
    header = (
        "capital",
        "largest",
        "both",
        "gain",
        "loss",
        "crossed",
        "flipped",
        "same",
        "joint",
        "ties",
        "blank",
    )
    print("method", *header, sep="\t")
    names = list(ORIGINAL)
    if title == "all":
        names.extend(
            key
            for key in sorted(rows[0].choices)
            if key.startswith("other_") or "/" in key
        )
    for method in names:
        totals = tally(rows, method)
        print(method, *(totals[k] for k in header), sep="\t")


def compare(a: list[Case], b: list[Case]) -> None:
    """Direct and discovered predictions must survive the transfer intervention."""
    for left, right in zip(a, b, strict=True):
        if left.place != right.place or any(
            left.choices[k] != right.choices[k] for k in ("direct", "discovered")
        ):
            raise ValueError("Discovery changed in the stricter condition")
    for method in ("transfer", "role", "separate", "combined"):
        print(
            method,
            "both before, both after screen",
            Counter(
                (x.both(method), y.both(method)) for x, y in zip(a, b, strict=True)
            ),
        )
    for side, kind in enumerate(("capital", "largest")):
        counts: Counter[tuple[bool, bool]] = Counter()
        for trial in a:
            answer = [trial.capital if side == 0 else trial.largest]
            before = trial.choices["transfer"][side] == answer
            after = trial.choices["role"][side] == answer
            counts[(before, after)] += 1
        print(kind, "unique transfer, unique role in segments", counts)


def study(source: str, *, details: bool) -> None:
    """Compare both ways of excluding a cue while checking the shared discovery."""
    before = cases(source, article=False)
    after = cases(source, article=True)
    compare(before, after)
    for group, rows in (("segment", before), ("article", after)):
        print(source, group)
        report(rows, "all")
        report([c for c in rows if c.unsupported()], "no order")
        for kind in ("state", "province", "other"):
            report([c for c in rows if c.place.group == kind], kind)
        if details:
            keys = ("combined", "transfer", "role", "separate", "other_role")
            print("name", "references", "no order", *keys, sep="\t")
            for c in rows:
                print(
                    c.place.name,
                    (c.capital, c.largest),
                    c.unsupported(),
                    *(c.choices[k] for k in keys),
                    sep="\t",
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=SOURCES, default="structured")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    study(args.source, details=args.details)
