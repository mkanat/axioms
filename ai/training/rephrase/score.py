"""Score blind rewrites against held-out English links of different strengths."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.tatoeba import words
from ai.training.rephrase.exchanges import DATA, OUT, WIDTH, Words
from ai.training.rephrase.run import Edit, different, preserved
from ai.training.rephrase.study import EXCHANGE, OPTIONAL, RULES, parse

if TYPE_CHECKING:
    from collections.abc import Iterator

type Targets = dict[int, set[Words]]
type Panels = dict[str, Targets]


class Row(NamedTuple):
    """A source utterance and the information required to audit selection."""

    uid: int
    owner: str
    group: int
    text: Words
    plain: str


def rows(panel: str) -> Iterator[Row]:
    """Read each sentence with its Tatoeba ID, owner and component."""
    with (
        (DATA / f"{panel}.txt").open(encoding="utf-8") as texts,
        (DATA / f"{panel}.ids").open(encoding="utf-8") as ids,
        (DATA / f"{panel}.groups").open(encoding="utf-8") as groups,
        (DATA / f"{panel}.owners").open(encoding="utf-8") as names,
    ):
        for line, uid, group, owner in zip(texts, ids, groups, names, strict=True):
            yield Row(
                int(uid),
                owner.strip(),
                int(group),
                tuple(line.casefold().split()),
                words(line),
            )


def trim(a: Words, b: Words) -> Edit:
    """Find the shortest contiguous exchange after fixing the common prefix."""
    start = 0
    while start < min(len(a), len(b)) and a[start] == b[start]:
        start += 1
    a, b = a[start:], b[start:]
    while a and b and a[-1] == b[-1]:
        a, b = a[:-1], b[:-1]
    return Edit(start, a, b)


def categories(change: Edit) -> Iterator[str]:
    """Name answer subsets only after construction. Any miss stays in all."""
    yield "all"
    _, x, y = change
    if max(len(x), len(y)) > WIDTH or not all(w[0].isalpha() for w in x + y):
        yield "wide"
        return
    if not x or not y:
        yield "optional"
        yield "that" if x + y == ("that",) else "rest"
    else:
        yield "exchange"
        if preserved(x, y):
            yield "letter"
        if different(x, y):
            yield "other"


def references(panel: str, source: dict[int, Row]) -> Panels:
    """Keep full alternative utterances as references, including punctuation."""
    groups: Panels = {}
    totals: Counter[str] = Counter()
    with (DATA / f"{panel}.links").open(encoding="utf-8") as f:
        for line in f:
            i, j, direct, shared = map(int, line.split())
            a, b = source[i], source[j]
            if a.group != b.group:
                raise ValueError("Split link")
            if a.plain == b.plain or (not direct and shared < 2):
                continue
            tag = "D" if direct else "I"
            for name in categories(trim(a.text, b.text)):
                key = f"{tag}_{name}"
                totals[key] += 1
                target = groups.setdefault(key, defaultdict[(int, set[Words])](set))
                target[i].add(b.text)
                target[j].add(a.text)
    print("Pairs", dict(sorted(totals.items())))
    return groups


def results(panel: str, source: dict[int, Row]) -> Iterator[tuple[Row, dict[str, str]]]:
    """Align proposals to source rows without reordering any evidence."""
    with (OUT / f"{panel}.tsv").open(encoding="utf-8") as stream:
        methods = next(stream).split()
        if tuple(methods) != RULES:
            raise ValueError("Changed rules")
        for row, line in zip(source.values(), stream, strict=True):
            yield row, dict(zip(methods, line.rstrip("\n").split("\t"), strict=True))


def main(panel: str) -> None:
    """Count every eligible source and report absence, success and diversity."""
    source = {row.uid: row for row in rows(panel)}
    groups = references(panel, source)
    completed: Counter[tuple[str, str]] = Counter()
    right: Counter[tuple[str, str]] = Counter()
    counts: Counter[str] = Counter()
    edits: dict[tuple[str, str], Counter[tuple[Words, Words]]] = defaultdict(Counter)
    for row, fields in results(panel, source):
        counts.update(k for k, v in fields.items() if v != "-")
        targets = {k: s[row.uid] for k, s in groups.items() if row.uid in s}
        if not targets:
            continue
        for method, value in fields.items():
            if value == "-":
                continue
            edit, _, _ = parse(row.text, value)
            candidate = edit.apply(row.text)
            for label, goals in targets.items():
                pair = (label, method)
                completed[pair] += 1
                if candidate in goals:
                    right[pair] += 1
                    edits[pair][min((edit.old, edit.new), (edit.new, edit.old))] += 1
    print("All", len(source), dict(counts))
    for tag in ("D", "I"):
        for rules, types in (
            (EXCHANGE, ("all", "exchange", "letter", "other")),
            (OPTIONAL, ("all", "optional", "that", "rest")),
        ):
            keys = [f"{tag}_{k}" for k in types]
            print("Rule", *(f"{k} {len(groups[k])}" for k in keys), sep="\t")
            for rule in rules:
                print(
                    rule,
                    *(f"{right[(k, rule)]}/{completed[(k, rule)]}" for k in keys),
                    sep="\t",
                )
        for method in (
            "free",
            "free_other",
            "shared",
            "coverage",
            "apart",
            "letter_coverage",
            "other_coverage",
            "other_apart",
            "optional",
            "rest",
        ):
            kinds = edits[(f"{tag}_all", method)]
            print(
                tag,
                method,
                len(kinds),
                *(
                    f"{' '.join(x)}/{' '.join(y)} ({n})"
                    for (x, y), n in kinds.most_common(6)
                ),
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=["dev", "test"])
    main(parser.parse_args().panel)
