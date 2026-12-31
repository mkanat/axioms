"""Cross the anonymous ballots after validating every visible placement."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.mobility.blind.panel import BASE, CELLS, NAMES, QUOTA, render
from ai.training.simple.mobility.positions import addresses, entries
from ai.training.simple.mobility.train import HOME, OUT, token_rows

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

DEST = Path(__file__).resolve().parent
ALLOWED = ("EBNDMU", "YGCU", "FAXU")
FIELDS = (
    "same",
    "supported",
    "contradiction",
    "fluent",
    "usable",
    "strict",
    "any_contradiction",
    "unresolved",
    "same_meaning_code",
    "same_support_code",
    "same_fluency_code",
)


def read(path: Path) -> dict[int, str]:
    """Allow only the three defined codes and the supplied sequential IDs."""
    result = {}
    with path.open(encoding="utf-8") as f:
        for i, raw in enumerate(f, 1):
            key, code = raw.rstrip("\n").split("\t")
            if (
                int(key) != i
                or len(code) != 3
                or any(v not in opts for v, opts in zip(code, ALLOWED, strict=True))
            ):
                raise ValueError((path, key, code))
            result[i] = code
    if len(result) != len(CELLS) * QUOTA:
        raise ValueError(f"Missing judgments in {path}")
    return result


def usable(code: str) -> bool:
    """Require a same or weaker claim, supported and at least locally grammatical."""
    return code[0] in "EB" and code[1] == "Y" and code[2] in "FA"


def decisions(a: str, b: str) -> tuple[bool, ...]:
    """Require two votes for affirmative readings, preserving disagreement separately."""
    return (
        a[0] == b[0] == "E",
        a[1] == b[1] == "Y",
        a[1] == b[1] == "C",
        a[2] == b[2] == "F",
        usable(a) and usable(b),
        a == b == "EYF",
        "C" in {a[1], b[1]},
        "U" in a + b,
        a[0] == b[0],
        a[1] == b[1],
        a[2] == b[2],
    )


class Reading(NamedTuple):
    """An anonymous reading recovered after all sheets were committed."""

    reader: str
    number: int
    trial: int
    cell: str
    page: int
    k: int
    i: int
    alternative: str
    offered: bool
    code: str


def recover(raw: str, votes: dict[str, dict[int, str]]) -> Reading:
    """Join one randomized question to an unused rating."""
    name, number, trial, cell, page, k, i, alternative, yes = raw.rstrip("\n").split(
        "\t"
    )
    return Reading(
        name,
        int(number),
        int(trial),
        cell,
        int(page),
        int(k),
        int(i),
        alternative,
        yes == "1",
        votes[name].pop(int(number)),
    )


def decode() -> Iterator[Reading]:
    """Check that readers saw exactly the assigned case-folded passage."""
    source, _ = addresses("calibrate")
    rows = list(token_rows(source))
    lexicon = entries(OUT / "exchanges.tsv")
    votes = {name: read(DEST / f"{name}.tsv") for name in NAMES}
    visible = {
        name: (BASE / f"{name}.tsv").read_text(encoding="utf-8").splitlines()
        for name in NAMES
    }
    with (BASE / "key.tsv").open(encoding="utf-8") as f:
        for raw in f:
            item = recover(raw, votes)
            e = lexicon[item.k]
            shown = tuple(item.alternative.split())
            if len(shown) != len(e.y) or item.offered != (shown == e.y):
                raise ValueError("Inconsistent alternatives")
            expected = (
                str(item.number) + "\t" + render(rows[item.page], item.i, e, shown)
            )
            if visible[item.reader][item.number - 1] != expected:
                raise ValueError("Misassigned passage")
            yield item
    if any(votes.values()):
        raise ValueError("Some ratings were not used")


def pool(
    items: Iterable[Reading],
) -> dict[int, tuple[tuple[Reading, Reading], tuple[Reading, Reading]]]:
    """One vote per reader per trial, two readers per alternative."""
    grouped: defaultdict[int, list[Reading]] = defaultdict(list)
    balance: Counter[tuple[str, tuple[str, ...]]] = Counter()
    for item in items:
        grouped[item.trial].append(item)
    results = {}
    for i, replies in grouped.items():
        if len(replies) != 4 or {r.reader for r in replies} != set(NAMES):
            raise ValueError("Missing blind reader")
        if len({(r.cell, r.k, r.i, r.page) for r in replies}) != 1:
            raise ValueError("Changed context")
        a, b = (r for r in replies if r.offered)
        c, d = (r for r in replies if not r.offered)
        if a.alternative != b.alternative or c.alternative != d.alternative:
            raise ValueError("Unbalanced alternatives")
        balance[(a.cell, tuple(sorted([a.reader, b.reader])))] += 1
        results[i] = ((a, b), (c, d))
    for cell in CELLS:
        for pair in combinations(sorted(NAMES), 2):
            if balance[(cell, pair)] != QUOTA // 6:
                raise ValueError(f"Unequal balance in {cell}")
    return results


def cues(rows: list[list[str]], r: Reading, w: int) -> Iterator[str]:
    """Describe digits and conventional capital cues after allocation."""
    row = rows[r.page]
    if any(x[:1].isupper() for x in row[max(1, r.i) : r.i + w]):
        yield "capital"
    else:
        yield "lower"
    excerpt = row[max(0, r.i - 18) : r.i + w + 18]
    if any(any(ch.isdigit() for ch in token) for token in excerpt):
        yield "digits"
    else:
        yield "no-digits"


def add(counts: Counter[str], values: tuple[bool, ...], a: Reading, b: Reading) -> None:
    """Count consensus and both independent raw scores for one alternative."""
    counts["cases"] += 1
    for key, ok in zip(FIELDS, values, strict=True):
        counts[key] += int(ok)
    for code in (a.code, b.code):
        for j, v in enumerate(code):
            counts[f"{j}_{v}"] += 1


def write(
    records: dict[int, tuple[tuple[Reading, Reading], tuple[Reading, Reading]]],
) -> None:
    """Report the complete paired denominator by cell, plus the composition checks."""
    path, _ = addresses("calibrate")
    raw = [line.split(" ") for line in path.read_text(encoding="utf-8").splitlines()]
    dictionary = entries(OUT / "exchanges.tsv")
    with (HOME / "calibrate.meta").open(encoding="utf-8") as f:
        urls = [line.rstrip("\n").split("\t")[7] for line in f]
    with (DEST / "placements.tsv").open("w", encoding="utf-8") as f:
        print(
            "trial",
            "cell",
            "round",
            "support",
            "source",
            "proposal",
            "rival",
            "ordinary_article",
            sep="\t",
            file=f,
        )
        for i, ((a, _), (b, _)) in sorted(records.items()):
            e = dictionary[a.k]
            print(
                i,
                a.cell,
                e.round,
                e.support,
                " ".join(e.x),
                a.alternative,
                b.alternative,
                urls[a.page],
                sep="\t",
                file=f,
            )
    totals: defaultdict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    switches: defaultdict[tuple[str, str], Counter[int]] = defaultdict(Counter)
    with (DEST / "trials.tsv").open("w", encoding="utf-8") as f:
        print(
            "cell",
            "trial",
            "article",
            "position",
            "entry",
            "proposal",
            "first",
            "second",
            "code1",
            "code2",
            *FIELDS,
            sep="\t",
            file=f,
        )
        for i, options in sorted(records.items()):
            first = options[0][0]
            n = len(dictionary[first.k].x)
            labels = [first.cell, "all", *cues(raw, first, n)]
            pair = []
            for name, (a, b) in zip(("selected", "rival"), options, strict=True):
                values = decisions(a.code, b.code)
                pair.append(values)
                print(
                    a.cell,
                    i,
                    a.page,
                    a.i,
                    a.k,
                    name,
                    a.reader,
                    b.reader,
                    a.code,
                    b.code,
                    *map(int, values),
                    sep="\t",
                    file=f,
                )
                for label in labels:
                    add(totals[(label, name)], values, a, b)
            for k, u, v in zip(FIELDS, *pair, strict=True):
                for label in labels:
                    switches[(label, k)][int(u) - int(v)] += 1
    columns = [
        "cases",
        *FIELDS,
        *(f"{i}_{c}" for i, options in enumerate(ALLOWED) for c in options),
    ]
    with (DEST / "summary.tsv").open("w", encoding="utf-8") as f:
        print("cell", "proposal", *columns, sep="\t", file=f)
        for (label, name), counts in sorted(totals.items()):
            print(label, name, *(counts[c] for c in columns), sep="\t", file=f)
    with (DEST / "paired.tsv").open("w", encoding="utf-8") as f:
        print(
            "cell", "measure", "selected_only", "same", "rival_only", sep="\t", file=f
        )
        for (label, k), votes in sorted(switches.items()):
            print(label, k, votes[1], votes[0], votes[-1], sep="\t", file=f)


if __name__ == "__main__":
    write(pool(decode()))
