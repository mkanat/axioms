"""Blindly inspect which pairs of written forms could preserve a proposition."""

from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
from typing import TYPE_CHECKING

from ai.training.questions.challenge import Challenge
from ai.training.questions.panel import HERE, WORK

if TYPE_CHECKING:
    from ai.training.questions.run import Edit


def order(fields: tuple[str, ...]) -> bytes:
    """Choose an order independent of membership in an experimental condition."""
    return sha256(" ".join(fields).encode()).digest()


def answers(
    task: str, pairs: set[tuple[str, ...]], *, collect: bool
) -> dict[tuple[str, ...], str]:
    """Prepare anonymous reading sheets and check the typed judgments."""
    ranked = sorted(pairs, key=order)
    if not collect:
        (WORK / f"{task}.tsv").write_text(
            "".join(f"{i}\t" + "\t".join(row) + "\n" for i, row in enumerate(ranked)),
            encoding="utf-8",
        )
        print(task, len(ranked))
        return {}
    result = dict.fromkeys(ranked, "")
    for writer in "ab":
        lines = (WORK / f"{task}-{writer}.tsv").read_text(encoding="utf-8").splitlines()
        for i, (row, line) in enumerate(zip(ranked, lines, strict=True)):
            number, value = line.split("\t")
            if number != str(i) or value not in {"1", "0", "?"}:
                raise ValueError(f"Invalid judgment for {task} at {i}")
            result[row] += value
    return result


def systems() -> dict[str, set[Edit]]:
    """Take the actual forward entries, counted once per original spelling."""
    sample = Challenge()
    first = set(sample.first.match.values())
    again = set(sample.again.match.values())
    checked = set(sample.checked.match.values())
    oneway = set(sample.extra["oneway"].match.values())
    return {
        "first": first,
        "added": again - first,
        "again": again,
        "checked": checked,
        "oneway": oneway,
    }


def run(*, collect: bool, verify: bool) -> None:
    """Keep the review material independent of prediction and corpus selection."""
    rules = systems()
    all_pairs: set[Edit] = set().union(*rules.values())
    file = HERE / "meaning.tsv"
    header = ["x", "h", "y", "lexical", "proposition", *rules]
    if verify:
        labels = file.read_text(encoding="utf-8").splitlines()
    else:
        lexical = answers("lexical", {(r.x, r.y) for r in all_pairs}, collect=collect)
        changes = answers("proposition", {tuple(r) for r in all_pairs}, collect=collect)
        if not collect:
            return
        labels = ["\t".join(header)]
        for r in sorted(all_pairs):
            membership = [str(int(r in subset)) for subset in rules.values()]
            labels.append("\t".join([*r, lexical[(r.x, r.y)], changes[r], *membership]))
        file.write_text("\n".join(labels) + "\n", encoding="utf-8")
    if labels[0].split("\t") != header:
        raise ValueError("Wrong header")
    inspect(rules, all_pairs, labels[1:])


def inspect(
    rules: dict[str, set[Edit]], all_pairs: set[Edit], labels: list[str]
) -> None:
    """Check each row and summarize the paired results."""
    counts: dict[str, Counter[tuple[str, str]]] = {name: Counter() for name in rules}
    by_word: dict[str, dict[str, bool]] = {"again": {}, "oneway": {}}
    for r, line in zip(sorted(all_pairs), labels, strict=True):
        x, h, y, a, b, *check = line.split("\t")
        if (x, h, y) != r or check != [
            str(int(r in subset)) for subset in rules.values()
        ]:
            raise ValueError(f"Review differs at {r}")
        if len(a) != 2 or len(b) != 2 or set(a + b) - set("10?"):
            raise ValueError("Invalid reviewer marks")
        for name, subset in rules.items():
            if r in subset:
                counts[name][(a, b)] += 1
                if name in by_word:
                    by_word[name][x] = b == "11"
    for name, c in counts.items():
        print(
            name,
            c.total(),
            "shared lexical",
            sum(n for (a, _), n in c.items() if a == "11"),
            "same proposition",
            sum(n for (_, b), n in c.items() if b == "11"),
            c,
        )
    reciprocal, oneway = by_word["again"], by_word["oneway"]
    print(
        "Same original words",
        Counter((reciprocal[x], oneway[x]) for x in reciprocal.keys() & oneway.keys()),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--collect", action="store_true")
    group.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    run(collect=args.collect, verify=args.verify)
