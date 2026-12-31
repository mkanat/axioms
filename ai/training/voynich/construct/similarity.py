"""Align detected alternatives, then ask what their other positions predict."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from typing import TYPE_CHECKING
from zipfile import ZipFile

from . import data
from .columns import part
from .english.constraints import column, edges, margins, ranking
from .english.samples import SAMPLES, samples
from .score import RESULTS, save

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .data import Rows
    from .english.constraints import Lists
    from .score import Values

DIGEST = "cbda5ea6eef7f36a97a43d4a75f85e07fccbb4f23657d27b4ccbc93e2646ab59"
type Slot = tuple[int, str, str, set[str]]
type Scores = tuple[float, ...]


def overlap(a: set[str], b: set[str]) -> float:
    """Fraction of the union witnessed on both sides."""
    return len(a & b) / len(a | b) if a or b else 0.0


def partners(rows: Lists) -> dict[str, str]:
    """Find mutual best matches among rows sharing two or more positions."""
    inverse: Lists = defaultdict(set)
    for w, row in rows.items():
        for p in row:
            inverse[p].add(w)
    best = {}
    for x, row in rows.items():
        counts = Counter(y for p in row for y in inverse[p] if x != y)
        choices = [
            (-Fraction(n, len(row) + len(rows[y]) - n), y)
            for y, n in counts.items()
            if n >= 2
        ]
        if choices:
            best[x] = min(choices)[1]
    return {x: y for x, y in best.items() if best.get(y) == x}


def shuffled(pairs: dict[str, str]) -> dict[str, str]:
    """Deterministically exchange partners, keeping the participating origins."""
    names = sorted(pairs, key=lambda w: sha256(w.encode()).digest())
    return dict(zip(names, names[::-1], strict=True))


def slots(col: Lists, d: int) -> Iterator[Slot]:
    """Place both origins at zero, taking only neighbors that satisfy the rule."""
    for _, (x, y) in ranking(col, d)[:10]:
        a, b = col[x], col[y]
        diff = margins(edges(a, d), edges(b, d), len(a), len(b))
        yield (
            d,
            x,
            y,
            {
                w
                for k, words in ((1, a), (-1, b))
                for w in words
                if k * diff[part(w, d)] > 0
            },
        )


def contacts(rows: Rows, blocked: set[str]) -> Lists:
    """Record all other positions, removing the defining columns."""
    result: Lists = defaultdict(set)
    for d in (1, -1):
        for w, origins in column(rows, -d).items():
            result[w].update({f"{d:+}{x}" for x in origins} - blocked)
    return result


def merge(rows: Lists, mates: dict[str, str]) -> Lists:
    """Align two signed origins by giving them the same representative."""
    return {w: {min(x, mates.get(x, x)) for x in row} for w, row in rows.items()}


@dataclass
class Alignment:
    """All learned relationships, with no access to any examiner."""

    groups: list[Slot]
    blocked: set[str]
    rows: list[Lists]
    mates: dict[str, str]

    @classmethod
    def learn(cls, train: Rows) -> Alignment:
        """Align anchors on the side away from the candidate slot."""
        groups = [s for d in (1, -1) for s in slots(column(train, d), d)]
        blocked = {f"{d:+}{o}" for d, x, y, _ in groups for o in (x, y)}
        raw = contacts(train, blocked)
        mates = {}
        control = {}
        for d in (1, -1):
            outward = {
                f"{d:+}{x}": row
                for x, row in column(train, -d).items()
                if f"{d:+}{x}" not in blocked
            }
            match = partners(outward)
            mates.update(match)
            control.update(shuffled(match))
        letters = {w: {f"{d:+}{part(w, d)}" for d in (1, -1)} for w in raw}
        return cls(
            groups,
            blocked,
            [raw, merge(raw, mates), merge(raw, control), letters],
            mates,
        )


def noun_sets(archive: ZipFile) -> tuple[dict[str, str], Lists]:
    """Keep the file number and immediate hypernyms of each noun synset."""
    categories = {}
    parents = {}
    for line in archive.read("wordnet/data.noun").decode().splitlines():
        if line.startswith(" "):
            continue
        fields = line.split("|")[0].split()
        offset = 4 + 2 * int(fields[3], 16)
        categories[fields[0]] = fields[1]
        parents[fields[0]] = {
            "p" + fields[j + 1]
            for j in range(offset + 1, offset + 1 + 4 * int(fields[offset]), 4)
            if fields[j] == "@"
        }
    return categories, parents


def dictionary() -> dict[str, Lists]:
    """Read noun sets only for grading, retaining the order in the noun index."""
    source = data.SOURCE.with_name("wordnet.zip")
    if sha256(source.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected WordNet archive")
    results: dict[str, Lists] = {name: {} for name in ("close", "broad", "first")}
    with ZipFile(source) as archive:
        categories, parents = noun_sets(archive)
        for line in archive.read("wordnet/index.noun").decode().splitlines():
            if line.startswith(" "):
                continue
            fields = line.split()
            word = fields[0]
            if not word.isalpha():
                continue
            senses = fields[-int(fields[2]) :]
            results["broad"][word] = {categories[s] for s in senses}
            results["close"][word] = set(senses).union(*(parents[s] for s in senses))
            results["first"][word] = {senses[0]} | parents[senses[0]]
    return results


def panels() -> Iterator[tuple[str, str, Rows, dict[str, Rows]]]:
    """Use the original held documents, including foldout grouping."""
    for panel in data.MAIN:
        for i in SAMPLES:
            excerpts = samples()[i]
            yield (
                str(i),
                panel,
                [
                    row
                    for e in excerpts
                    if e.fold != data.MAIN.index(panel)
                    for row in e.sentences
                ],
                {
                    e.doc: e.sentences
                    for e in excerpts
                    if e.fold == data.MAIN.index(panel)
                },
            )
        for key in (panel, "j" + panel[1]):
            train, test = data.divide(data.SOURCE, key)
            docs: dict[str, Rows] = defaultdict(list)
            for r in test:
                docs[r.folio].append(r.line)
            yield "eva" if key == panel else "joined", key, data.lines(train), docs


def credit(pos: list[Scores], neg: list[Scores]) -> Scores:
    """Average all comparisons, counting ties as half."""
    return tuple(
        sum((a > b) + 0.5 * (a == b) for a in yes for b in no) / (len(pos) * len(neg))
        for yes, no in zip(zip(*pos, strict=True), zip(*neg, strict=True), strict=True)
    )


def exams(model: Alignment, docs: dict[str, Rows]) -> tuple[Lists, Lists]:
    """Build independent association and placement checks from withheld documents."""
    held = [r for doc in docs.values() for r in doc]
    raw = model.rows[0]
    pages: Lists = defaultdict(set)
    for name, doc in docs.items():
        for row in doc:
            for w in row:
                pages[w].add(name)
    novel = {
        w: row - raw.get(w, set()) for w, row in contacts(held, model.blocked).items()
    }
    return pages, novel


def compare(total: Counter[str], yes: list[Scores], no: list[Scores]) -> None:
    """Count strict matched triples and choices among previously unresolved ties."""
    for a in yes:
        for b in no:
            total["n"] += 1
            for i, key in enumerate(("literal", "aligned", "shuffled")):
                total[key] += int(a[i] > b[i]) * 2 + int(a[i] == b[i])
            if a[0] == b[0]:
                if a[1] != b[1]:
                    total["breaks"] += 1
                    total["right"] += int(a[1] > b[1])
                if a[2] != b[2]:
                    total["control"] += 1
                    total["correct"] += int(a[2] > b[2])


def eligible(inventory: Lists, x: str, y: str) -> bool:
    """Check two entries without materializing a copy of the entire lexicon."""
    return x in inventory and y in inventory


def questions(
    model: Alignment, train: Rows, docs: dict[str, Rows], lex: dict[str, Lists]
) -> Iterator[Values]:
    """Compare alternatives conditional on the same rule and count bins."""
    pages, novel = exams(model, docs)
    frequency = (
        Counter(w for r in train for w in r),
        Counter(w for doc in docs.values() for r in doc for w in r),
    )
    tests = {**lex, "pages": pages, "novel": novel}
    totals: dict[str, list[Scores]] = defaultdict(list)
    strict: dict[str, Counter[str]] = defaultdict(Counter)
    trials: Counter[str] = Counter()
    distinct: Lists = defaultdict(set)
    for _, _, _, group in model.groups:
        words = sorted(w for w in group if len(model.rows[0].get(w, set())) >= 2)
        for x in words:
            buckets: dict[tuple[str, int, int], tuple[list[Scores], list[Scores]]] = (
                defaultdict(lambda: ([], []))
            )
            exact: dict[
                tuple[str, int, int, float], tuple[list[Scores], list[Scores]]
            ] = defaultdict(lambda: ([], []))
            for y in words:
                if x == y:
                    continue
                scores = tuple(overlap(r[x], r[y]) for r in model.rows)
                for name, truth in tests.items():
                    if eligible(truth if name in lex else pages, x, y):
                        match = bool(truth.get(x, set()) & truth.get(y, set()))
                        key = (
                            name,
                            frequency[0][y].bit_length(),
                            0 if name in lex else frequency[1][y].bit_length(),
                        )
                        buckets[key][int(match)].append(scores)
                        exact[
                            (
                                name,
                                frequency[0][y],
                                0 if name in lex else frequency[1][y],
                                scores[-1],
                            )
                        ][int(match)].append(scores)
            for (name, _, _, _), (no, yes) in exact.items():
                if no and yes:
                    compare(strict[name], yes, no)
            for (name, _, _), (neg, pos) in buckets.items():
                if pos and neg:
                    distinct[name].add(x)
                    trials[name] += len(pos) * len(neg)
                    totals[name].append(credit(pos, neg))
    for name in tests:
        yield (
            "exact",
            name,
            *(
                strict[name][k]
                for k in (
                    "n",
                    "literal",
                    "aligned",
                    "shuffled",
                    "breaks",
                    "right",
                    "control",
                    "correct",
                )
            ),
        )
        rows = totals[name]
        yield (
            (
                name,
                len(distinct[name]),
                len(rows),
                trials[name],
                *(f"{sum(values):.9f}" for values in zip(*rows, strict=True)),
            )
            if rows
            else (name, 0, 0, 0, 0, 0, 0, 0)
        )


def examples(model: Alignment, docs: dict[str, Rows]) -> Iterator[Values]:
    """Keep the best supported new links, with held outcomes where observable."""
    raw, aligned = model.rows[:2]
    held = contacts([r for doc in docs.values() for r in doc], model.blocked)
    found = set()
    options = []
    for d, x, y, group in model.groups:
        words = sorted(w for w in group if len(model.rows[0].get(w, set())) >= 2)
        for a, b in combinations(words, 2):
            if (a, b) in found:
                continue
            found.add((a, b))
            other = raw[b] - raw[a]
            links = sorted(
                (p, model.mates[p])
                for p in raw[a] - raw[b]
                if model.mates.get(p) in other
            )
            if links:
                options.append(
                    (
                        -len(links),
                        -overlap(aligned[a], aligned[b]),
                        a,
                        b,
                        d,
                        x,
                        y,
                        links,
                    )
                )
    for n, score, a, b, d, x, y, links in sorted(options)[:5]:
        new = (held.get(a, set()) & held.get(b, set())) - raw[a] - raw[b]
        yield (
            d,
            x,
            y,
            a,
            b,
            -n,
            f"{-score:.5f}",
            ",".join(p + "/" + q for p, q in links),
            int(a in held and b in held),
            ",".join(sorted(new)) or "-",
        )


def neighbors(model: Alignment, docs: dict[str, Rows]) -> Iterator[Values]:
    """List mutual nearest alternatives within at least one common rule."""
    raw, aligned = model.rows[:2]
    pool: Lists = defaultdict(set)
    for _, _, _, group in model.groups:
        eligible = {w for w in group if len(raw.get(w, set())) >= 2}
        for w in eligible:
            pool[w].update(eligible - {w})
    best = {}
    for x, choices in pool.items():
        scores = [
            (-overlap(aligned[x], aligned[y]), y)
            for y in choices
            if len(aligned[x] & aligned[y]) >= 2
        ]
        if scores:
            best[x] = min(scores)[1]
    pages, novel = exams(model, docs)
    for x, y in sorted(best.items()):
        if x < y and best.get(y) == x:
            yield (
                x,
                y,
                len(raw[x] & raw[y]),
                len(raw[x] | raw[y]),
                len(aligned[x] & aligned[y]),
                len(aligned[x] | aligned[y]),
                len(pages[x]),
                len(pages[y]),
                len(pages[x] & pages[y]),
                ",".join(sorted(novel.get(x, set()) & novel.get(y, set()))),
            )


def checked_pairs(model: Alignment, docs: dict[str, Rows]) -> Iterator[Values]:
    """Mark which mutual choices would also have survived literal alignment."""
    direct = Alignment(model.groups, model.blocked, [model.rows[0]] * 2, {})
    literal = {row[:2] for row in neighbors(direct, docs)}
    for row in neighbors(model, docs):
        yield (*row, int(row[:2] in literal))


def main() -> None:
    """Save all panels and example alignments."""
    lex = dictionary()
    results = []
    strict = []
    links = []
    pairs = []
    for sample, panel, train, docs in panels():
        model = Alignment.learn(train)
        for row in questions(model, train, docs, lex if sample.isdigit() else {}):
            if row[0] == "exact":
                strict.append((sample, panel, *row[1:]))
            else:
                results.append((sample, panel, *row))
        if not sample.isdigit():
            pairs.extend((sample, panel, *r) for r in checked_pairs(model, docs))
        links.extend((sample, panel, *r) for r in examples(model, docs))
    save(
        RESULTS / "similarity-neighbors.tsv",
        "sample panel a b shared union aligned_shared aligned_union pages_a pages_b common_pages new literal_pair",
        pairs,
    )
    save(
        RESULTS / "similarity-exact.tsv",
        "sample panel test n literal_twice aligned_twice shuffled_twice breaks right control correct",
        strict,
    )
    save(
        RESULTS / "similarity.tsv",
        "sample panel test targets groups comparisons literal aligned shuffled spelling",
        results,
    )
    save(
        RESULTS / "similarity-links.tsv",
        "sample panel offset first second a b links similarity partners observed new",
        links,
    )


if __name__ == "__main__":
    main()
