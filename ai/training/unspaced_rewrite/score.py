"""Compare predicted strings and their interior cuts with independent links."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.rephrase.exchanges import WIDTH
from ai.training.rephrase.run import different
from ai.training.rephrase.score import trim
from ai.training.unspaced_rewrite.learn import BASE, CUTS, DATA, PARTS, Source, digest
from ai.training.unspaced_rewrite.write import RULES, parse

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.rephrase.exchanges import Words

type Labels = dict[str, set[int]]


class Reference(NamedTuple):
    """The original words before and after dropping nonalphabetic symbols."""

    uid: int
    owner: str
    group: int
    original: Words
    projected: Words
    letters: str


def reference(panel: str) -> dict[int, Reference]:
    """Align by line and reject changes to projected words."""
    result = {}
    with (
        (BASE / f"{panel}.orig").open(encoding="ascii") as given,
        (DATA / f"{panel}.txt").open(encoding="utf-8") as texts,
        (DATA / f"{panel}.ids").open(encoding="ascii") as ids,
        (DATA / f"{panel}.groups").open(encoding="ascii") as groups,
        (DATA / f"{panel}.owners").open(encoding="utf-8") as owners,
    ):
        for line, raw, uid, group, owner in zip(
            given, texts, ids, groups, owners, strict=True
        ):
            words = tuple(line.lower().split())
            alphabet = tuple(
                "".join(c.lower() for c in w if c.isascii() and c.isalpha())
                for w in raw.split()
            )
            if tuple(filter(None, alphabet)) != words:
                raise ValueError("Unexpected projection")
            result[int(uid)] = Reference(
                int(uid),
                owner.strip(),
                int(group),
                tuple(raw.lower().split()),
                words,
                "".join(words),
            )
    return result


def categories(a: Reference, b: Reference) -> Iterator[str]:
    """Restrict the contrast on the original rows, independent of guessed spaces."""
    if a.letters == b.letters or not a.letters or not b.letters:
        return
    yield "all"
    _, x, y = trim(a.original, b.original)
    if x + y == ("that",):
        yield "that"
    else:
        yield "remaining"
    if (
        not x
        or not y
        or max(len(x), len(y)) > WIDTH
        or not all(w[0].isalpha() for w in x + y)
    ):
        return
    yield "exchange"
    if not different(x, y) or not all(w.isascii() for w in x + y):
        return
    yield "distinct"
    s, t = "".join(x), "".join(y)
    if min(len(s), len(t)) < 3 or s[:2] == t[:2] or s[-2:] == t[-2:]:
        return
    yield "far"
    if "planning" not in a.original + b.original:
        yield "unplanned"
    if a.owner == b.owner == "CK":
        yield "ck"
    if a.owner != b.owner and not {"CK", r"\N"}.intersection([a.owner, b.owner]):
        yield "cross"


def references(panel: str, truth: dict[int, Reference]) -> dict[int, Labels]:
    """Separate direct links and indirect evidence. Never follow a path of links."""
    labels: dict[int, Labels] = {}
    with (DATA / f"{panel}.links").open(encoding="ascii") as links:
        for line in links:
            i, j, direct, shared = map(int, line.split())
            if not direct and shared < 2:
                continue
            a, b = truth[i], truth[j]
            if a.group != b.group:
                raise ValueError("Linked across groups")
            domain = "D" if direct else "I"
            for tag in categories(a, b):
                name = domain + "_" + tag
                labels.setdefault(i, {}).setdefault(name, set()).add(j)
                labels.setdefault(j, {}).setdefault(name, set()).add(i)
    return labels


def variants(row: Words) -> Iterator[tuple[int, Words]]:
    """Delete one whole word, retaining the position where it occurred."""
    for i in range(len(row)):
        yield i, row[:i] + row[i + 1 :]


def filter_echoes(truth: dict[int, Reference], labels: dict[int, Labels]) -> None:
    """Exclude exact training letters or a single variable original word."""
    selected = {k for k, tags in labels.items() if "I_far" in tags or "D_far" in tags}
    letters = {truth[k].letters for k in selected}
    slots = {slot for k in selected for slot in variants(truth[k].projected)}
    # Keep the same exclusions across all versions of the training corpus.
    for row in Source("given", "full").rows("train"):
        letters.discard("".join(row))
        slots.difference_update(variants(row))
    fresh = {k for k in selected if truth[k].letters in letters}
    distant = {
        k for k in fresh if all(s in slots for s in variants(truth[k].projected))
    }
    for source in fresh:
        for domain in ("I", "D"):
            targets = labels[source].get(domain + "_far", set())
            for name, allowed in (("fresh", fresh), ("distant", distant)):
                if source in allowed and (others := targets & allowed):
                    labels[source][domain + "_" + name] = others


class Trial(NamedTuple):
    """A proposal can agree in letters, or in both letters and words."""

    uid: int
    label: str
    original: bool
    letters: set[str]
    words: set[str]
    answers: dict[str, Words]


def attempt(row: Words, fields: Iterable[str]) -> dict[str, Words]:
    """Apply the proposed changes subject to positional checks."""
    result: dict[str, Words] = {}
    for name, field in zip(RULES, fields, strict=True):
        if field == "-":
            continue
        edited = parse(field).apply(row)
        if "".join(edited) == "".join(row):
            raise ValueError("No change")
        result[name] = edited
    return result


def trials(
    source: Source, panel: str, truth: dict[int, Reference], labels: dict[int, Labels]
) -> Iterator[Trial]:
    """Score exactly the same responses under different reference conditions."""
    path = source.folder() / f"{panel}.tsv"
    print(path, digest(path))
    with path.open(encoding="ascii") as stream:
        if tuple(next(stream).split()) != RULES:
            raise ValueError("Changed response columns")
        for item, row, line in zip(
            truth.values(), source.rows(panel), stream, strict=True
        ):
            if "".join(row) != item.letters:
                raise ValueError("Unaligned letter stream")
            if item.uid not in labels:
                continue
            answers = attempt(row, line.rstrip("\n").split("\t"))
            flat = {name: "".join(value) for name, value in answers.items()}
            for label, targets in labels[item.uid].items():
                letters = {truth[t].letters for t in targets}
                words = {truth[t].projected for t in targets}
                yield Trial(
                    item.uid,
                    label,
                    row == item.projected,
                    {m for m, v in flat.items() if v in letters},
                    {m for m, v in answers.items() if v in words},
                    answers,
                )


def spelling(old: str, new: Words) -> tuple[str, ...]:
    """Hold the common prefix and suffix fixed, retaining only changed letters."""
    _, x, y = trim(tuple(old), tuple("".join(new)))
    return tuple(sorted(("".join(x), "".join(y))))


def report(
    source: Source, panel: str, truth: dict[int, Reference], labels: dict[int, Labels]
) -> None:
    """Count successes, group-weighted rates and distinct changed spellings."""
    total: Counter[str] = Counter()
    exact: dict[str, Counter[str]] = defaultdict(Counter)
    found: dict[str, Counter[str]] = defaultdict(Counter)
    typed: dict[str, Counter[str]] = defaultdict(Counter)
    changes: dict[str, Counter[tuple[str, ...]]] = defaultdict(Counter)
    nested: dict[str, Counter[int]] = defaultdict(Counter)
    recovered: dict[str, Counter[int]] = defaultdict(Counter)
    for t in trials(source, panel, truth, labels):
        label = t.label
        total[label] += 1
        found[label].update(t.letters)
        exact[label].update(t.words)
        typed[label].update(t.answers.keys())
        row = truth[t.uid]
        nested[label][row.group] += 1
        if "rate" in t.letters:
            recovered[label][row.group] += 1
            changes[label][spelling(row.letters, t.answers["rate"])] += 1
    for name, n in sorted(total.items()):
        groups = nested[name]
        weighted = sum(recovered[name][k] / v for k, v in groups.items()) / len(groups)
        print(
            name,
            n,
            *(
                f"{method} {found[name][method]}/{exact[name][method]}/{typed[name][method]}"
                for method in RULES
            ),
            sep="\t",
        )
        print(
            "rate",
            name,
            "groups",
            len(groups),
            f"{weighted:.4%}",
            "variety",
            len(changes[name]),
            changes[name].most_common(5),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=["dev", "test"])
    parser.add_argument("cuts", choices=CUTS, nargs="+")
    parser.add_argument("--part", choices=PARTS, default="full")
    parser.add_argument("--echoes", action="store_true")
    args = parser.parse_args()
    rows = reference(args.panel)
    tags = references(args.panel, rows)
    if args.echoes:
        filter_echoes(rows, tags)
    for method in args.cuts:
        report(Source(method, args.part), args.panel, rows, tags)
