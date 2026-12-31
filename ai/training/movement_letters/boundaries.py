"""Count exact word intervals and gap decisions on all held-out rows."""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import accumulate, pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.movement_letters.cuts import METHODS, Rule, units

if TYPE_CHECKING:
    from ai.training.questions.panel import Words


class Division(NamedTuple):
    """Cuts without End and word intervals including the outer boundaries."""

    gaps: set[int]
    words: set[tuple[int, int]]

    @classmethod
    def of(cls, units: Words) -> Division:
        """Keep the two ends of each word as a Collection."""
        edges = list(accumulate(map(len, units), initial=0))
        return cls(set(edges[1:-1]), set(pairwise(edges)))


def compare(
    counts: Counter[str], actual: Division, old: Division, new: Division
) -> None:
    """Add one changed case, contrasting both proposals on the same target."""
    counts["changed"] += 1
    added, removed = new.gaps - old.gaps, old.gaps - new.gaps
    counts["added"] += len(added)
    counts["add_hits"] += len(added & actual.gaps)
    counts["removed"] += len(removed)
    counts["remove_hits"] += len(removed - actual.gaps)
    counts["gaps"] += len(added) - len(removed)
    counts["hits"] += len(added & actual.gaps) - len(removed & actual.gaps)
    counts["words"] += len(new.words) - len(old.words)
    counts["right"] += len(new.words & actual.words) - len(old.words & actual.words)
    counts["gained"] += new == actual
    counts["lost"] += old == actual


def score(split: str) -> None:
    """Show how often a movement suggested a true or false boundary."""
    base: Counter[str] = Counter()
    edits: dict[str, Counter[str]] = {
        key: Counter() for key in METHODS if key != "given"
    }
    rules = [Rule.load(name) for name in edits if name != "inferred"]
    origins: dict[str, Counter[str]] = {k: Counter() for k in edits}
    for inferred, target in zip(units(split), units(split, given=True), strict=True):
        if not target:
            continue
        if "".join(target) != "".join(inferred):
            raise ValueError("Inferred letters differ from source")
        guess = Division.of(inferred)
        exact = Division.of(target)
        base["rows"] += 1
        base["desired"] += len(exact.gaps)
        base["units"] += len(exact.words)
        base["gaps"] += len(guess.gaps)
        base["hits"] += len(exact.gaps & guess.gaps)
        base["words"] += len(guess.words)
        base["right"] += len(exact.words & guess.words)
        base["exact"] += guess == exact
        for rule in rules:
            new = rule.apply(inferred)
            if new != inferred:
                if "".join(new) != "".join(inferred):
                    raise ValueError("Division changed letters")
                compare(edits[rule.name], exact, guess, Division.of(new))
                origins[rule.name][inferred[0]] += 1
    print(split, dict(base))
    print(
        "name changed gaps+ correct+ gaps- correct- gaps_f1 correct words words_f1 exact gained lost leading"
    )
    for name, diff in edits.items():
        gaps = base["gaps"] + diff["gaps"]
        hits = base["hits"] + diff["hits"]
        words = base["words"] + diff["words"]
        right = base["right"] + diff["right"]
        print(
            name,
            diff["changed"],
            diff["added"],
            diff["add_hits"],
            diff["removed"],
            diff["remove_hits"],
            f"{200 * hits / (base['desired'] + gaps):.3f}",
            right,
            words,
            f"{200 * right / (base['units'] + words):.3f}",
            base["exact"] + diff["gained"] - diff["lost"],
            diff["gained"],
            diff["lost"],
            origins[name].most_common(4),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    score(parser.parse_args().split)
