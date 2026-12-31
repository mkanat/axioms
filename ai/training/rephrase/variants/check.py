"""Check frozen rewrites against independently recorded English links."""

from __future__ import annotations

from collections import Counter
from math import fsum
from typing import TYPE_CHECKING, NamedTuple

from ai.training.rephrase.exchanges import DATA
from ai.training.rephrase.variants.collect import DEST, FOLDS, eligible, evidence, fold
from ai.training.rephrase.variants.variants import RULES, load

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.rephrase.exchanges import Words
    from ai.training.rephrase.variants.variants import Choices

EMPTY = ("-",) * len(RULES)


class Row(NamedTuple):
    """Input text and associated metadata for scoring."""

    group: str
    owner: str
    text: Words
    edits: Words


class Trial(NamedTuple):
    """One direction of one recorded link."""

    x: str
    y: str
    group: str
    separate: bool
    present: bool
    given: Words
    free: Words
    target: str
    shift: float

    def exchange(self) -> tuple[str, str]:
        """Give the same key to both directions of the same exchange."""
        return min(self.x, self.y), max(self.x, self.y)


def pairs() -> Iterator[tuple[int, int, str]]:
    """Separate direct links from strong indirect links."""
    with (DATA / "train.links").open(encoding="utf-8") as links:
        for row in links:
            a, b, direct, shared = map(int, row.split())
            if direct or shared >= 2:
                yield a, b, "D" if direct else "I"


def sources() -> dict[int, Row]:
    """Load only rows that participate in one of the two link panels."""
    needed = {key for a, b, _ in pairs() for key in (a, b)}
    result: dict[int, Row] = {}
    with (
        (DATA / "train.ids").open(encoding="utf-8") as ids,
        (DATA / "train.groups").open(encoding="utf-8") as groups,
        (DATA / "train.owners").open(encoding="utf-8") as names,
        (DATA / "train.txt").open(encoding="utf-8") as texts,
        (DEST / "open.tsv").open(encoding="utf-8") as edits,
    ):
        for uid, g, name, text, line in zip(
            ids, groups, names, texts, edits, strict=True
        ):
            if int(uid) in needed:
                result[int(uid)] = Row(
                    g.strip(),
                    name.strip(),
                    tuple(text.casefold().split()),
                    tuple(line.split()),
                )
    if result.keys() != needed:
        raise ValueError("Missing an English endpoint")
    return result


def position(left: Words, right: Words) -> int | None:
    """Find the changed position in an exact one-word exchange."""
    if len(left) != len(right):
        return None
    changed = [i for i, x in enumerate(left) if right[i] != x]
    if len(changed) == 1:
        i = changed[0]
        if eligible(left[i], right[i]):
            return i
    return None


def direction(
    src: Row,
    dst: Row,
    i: int,
    frozen: tuple[Choices, dict[str, dict[str, int]]],
    known: set[tuple[str, str]],
) -> Trial:
    """Compare one directional link with each choice and each cyclic shift."""
    choices, rotations = frozen
    separate = src.owner != dst.owner and r"\N" not in {src.owner, dst.owner}
    x, y = src.text[i], dst.text[i]
    prior = rotations.get(x, {})
    share = prior.get(y, 0) / max(sum(prior.values()), 1)
    answers = tuple(w for w, _ in choices[x]) if x in choices else EMPTY
    present = (min(x, y), max(x, y)) in known
    if not present and (y in answers or share):
        raise ValueError("Proposed answer without training evidence")
    return Trial(
        x, y, src.group, separate, present, answers, src.edits, f"{i}/{y}", share
    )


def trials() -> dict[str, list[Trial]]:
    """Evaluate the open edit and the edit with position supplied after learning."""
    rows = sources()
    by_fold = {i: load(i) for i in FOLDS}
    known = {i: {(x, y) for x, y, _ in evidence(i)} for i in FOLDS}
    result: dict[str, list[Trial]] = {"D": [], "I": []}
    for a, b, kind in pairs():
        left, right = rows[a], rows[b]
        if left.group != right.group:
            raise ValueError("Leak across partitions")
        i = position(left.text, right.text)
        if i is None:
            continue
        held = fold(left.group)
        for src, dst in ((left, right), (right, left)):
            result[kind].append(direction(src, dst, i, by_fold[held], known[held]))
    return result


def report(label: str, records: list[Trial]) -> None:
    """Show both exact hits and rates with equal weights per exchange or group."""
    pairs_seen = Counter(t.exchange() for t in records)
    groups = Counter(t.group for t in records)
    print(
        label,
        "directions",
        len(records),
        "groups",
        len(groups),
        "exchanges",
        len(pairs_seen),
        "available",
        sum(t.present for t in records),
        "any proposal",
        sum(t.given != EMPTY for t in records),
        "changed parallel",
        sum(t.given[1] != t.given[2] for t in records),
    )
    for scope in ("given", "free"):
        targets = [t.y if scope == "given" else t.target for t in records]
        answers = [t.given if scope == "given" else t.free for t in records]
        baseline = [a[1] == b for a, b in zip(answers, targets, strict=True)]
        for i, rule in enumerate(RULES):
            hits = [
                row[i] == target for row, target in zip(answers, targets, strict=True)
            ]
            selected = [t for t, hit in zip(records, hits, strict=True) if hit]
            group = fsum(1 / groups[t.group] for t in selected) / len(groups)
            unique = fsum(1 / pairs_seen[t.exchange()] for t in selected) / len(
                pairs_seen
            )
            gain = sum(b and not a for a, b in zip(baseline, hits, strict=True))
            loss = sum(a and not b for a, b in zip(baseline, hits, strict=True))
            print(
                scope,
                rule,
                len(selected),
                "gains",
                gain,
                "losses",
                loss,
                f"by group {group:.5f} by exchange {unique:.5f}",
            )
    matched = fsum(t.shift for t in records)
    unique = fsum(t.shift / pairs_seen[t.exchange()] for t in records) / len(pairs_seen)
    print(f"given rotations {matched:.3f} by exchange {unique:.5f}")


def positions(records: list[Trial]) -> None:
    """Separate changing the site of an edit from changing its occupant."""
    print("Hits by replacement choice", *RULES)
    for i, rule in enumerate(RULES):
        correct = [
            row
            for row in records
            if row.free[i].split("/")[0] == row.target.split("/")[0]
        ]
        totals = [sum(t.given[j] == t.y for t in correct) for j in range(len(RULES))]
        if totals[i] != sum(t.free[i] == t.target for t in records):
            raise ValueError("Mismatch reconstructing the open rewrite")
        print("Position", rule, len(correct), *totals)


def main() -> None:
    """Show the full panels and controls on repeated ownership."""
    for kind, items in trials().items():
        report(kind, items)
        positions(items)
        report(kind + " separate known owners", [t for t in items if t.separate])
        report(
            kind + " without the largest group", [t for t in items if t.group != "1276"]
        )
        report(
            kind + " changed parallel", [t for t in items if t.given[1] != t.given[2]]
        )
        for before, after in ((1, 2), (1, 4), (1, 5), (4, 5)):
            for i, j in ((before, after), (after, before)):
                effects = Counter(
                    (t.x, t.y) for t in items if t.given[i] != t.y == t.given[j]
                )
                print(
                    "Gains",
                    RULES[i],
                    "to",
                    RULES[j],
                    len(effects),
                    sum(effects.values()),
                    effects.most_common(5),
                )


if __name__ == "__main__":
    main()
