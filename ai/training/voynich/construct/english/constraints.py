"""Find contrasting columns and test their transfer to new neighbors."""

from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, pairwise
from typing import TYPE_CHECKING
from zipfile import ZipFile

from ai.training.corpus.prepare import DIGESTS, ROOT, brown_split
from ai.training.voynich.construct import data
from ai.training.voynich.construct.columns import part, sign
from ai.training.voynich.construct.score import save

from .measure import RESULTS
from .samples import SAMPLES, divide, samples

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.voynich.construct.data import Edge, Rows
    from ai.training.voynich.construct.score import Values

type Lists = dict[str, set[str]]
type Tagged = list[tuple[str, str, int]]
VERBS = (("is", "are"), ("was", "were"))
QUESTIONS = {1: (("a", "an"),), -1: VERBS}


def column(rows: Rows, d: int) -> Lists:
    """List distinct neighbors at signed offset d from each origin."""
    result: Lists = defaultdict(set)
    for row in rows:
        for x, y in zip(row, row[abs(d) :], strict=False):
            origin, neighbor = (x, y) if d > 0 else (y, x)
            result[origin].add(neighbor)
    return result


def margins(a: Counter[str], b: Counter[str], n: int, m: int) -> dict[str, int]:
    """Compare fractions without rounding."""
    return {s: a[s] * m - b[s] * n for s in a.keys() | b.keys()}


def edges(words: set[str], side: int) -> Counter[str]:
    """Count one edge per distinct neighbor."""
    return Counter(part(w, side) for w in words)


def ranking(col: Lists, d: int) -> list[tuple[Fraction, Edge]]:
    """Rank by exact balanced training credit, then lexical order."""
    groups = {x: edges(words, d) for x, words in col.items() if len(words) >= 20}
    ranked = []
    for x, y in combinations(sorted(groups), 2):
        n, m = len(col[x]), len(col[y])
        delta = margins(groups[x], groups[y], n, m)
        score = Fraction(2 * n * m + sum(map(abs, delta.values())), 4 * n * m)
        ranked.append((-score, (x, y)))
    return sorted(ranked)


def counts(votes: Iterable[int]) -> tuple[int, int, int]:
    """Save wins, ties and denominator."""
    c = Counter(votes)
    return c[1], c[0], c.total()


def transfer(
    train: Lists,
    held: Lists,
    pair: Edge,
    d: int,
    known: set[str],
) -> Values:
    """Test both edges only on neighbors new to both alternatives."""
    x, y = pair
    a, b = train[x], train[y]
    test = [held[w] for w in pair]
    result: Values = ()
    for side in (d, -d):
        diff = margins(edges(a, side), edges(b, side), len(a), len(b))
        if side == d:
            result += tuple(
                ",".join(sorted(s for s, v in diff.items() if v * k > 0))
                for k in (1, -1)
            )
        for k, words in zip((1, -1), test, strict=True):
            for subset in (words, words - known):
                result += counts(k * sign(diff.get(part(w, side), 0)) for w in subset)
    return result


def surrogate(col: Lists, pair: Edge, d: int) -> Lists:
    """Pool contacts of other origins with the same sign facing the neighbor."""
    groups: Lists = {}
    for x in pair:
        words: set[str] = set()
        for w, neighbors in col.items():
            if w not in pair and part(w, -d) == part(x, -d):
                words.update(neighbors)
        groups[x] = words
    return groups


def audit() -> dict[str, list[Tagged]]:
    """Recover original adjacency and tags for grading, checking excerpt identity."""
    source = ROOT / "raw/brown.zip"
    if sha256(source.read_bytes()).hexdigest() != DIGESTS["brown"]:
        raise ValueError("Unexpected Brown source")
    excerpts = {e.doc: e for group in samples() for e in group}
    result = {}
    previous: set[str] = set()
    with ZipFile(source) as archive:
        for docs in brown_split(archive).values():
            current = set()
            for doc in docs:
                e = excerpts[doc]
                rows = []
                for line in archive.read("brown/" + doc).decode("ascii").splitlines():
                    tokens = [item.rsplit("/", 1) for item in line.split()]
                    key = " ".join(w.casefold() for w, _ in tokens)
                    if not key or key in previous:
                        continue
                    current.add(key)
                    row = [
                        (w.casefold(), t.upper(), i)
                        for i, (w, t) in enumerate(tokens)
                        if w.isalpha()
                    ]
                    if row:
                        rows.append(row)
                selected = [
                    rows[e.first + i][: len(r)] for i, r in enumerate(e.sentences)
                ]
                if [tuple(w for w, _, _ in row) for row in selected] != e.sentences:
                    raise ValueError(doc)
                result[doc] = selected
            previous.update(current)
    return result


def grading(rows: list[Tagged]) -> tuple[Lists, Lists]:
    """Keep observed adjacent contrasts and unambiguous test noun numbers."""
    held: Lists = defaultdict(set)
    nouns: Lists = defaultdict(set)
    for row in rows:
        for w, t, _ in row:
            if t in {"NN", "NNS"}:
                nouns[t].add(w)
        for (x, t, i), (y, _, j) in pairwise(row):
            if j == i + 1:
                if t == "AT" and x in {"a", "an"}:
                    held[x].add(y)
                if t in {"NN", "NNS"} and y in {"is", "are", "was", "were"}:
                    held[y].add(x)
    return held, nouns


def positions(train: Rows) -> Lists:
    """Represent each word by the two signed immediate columns it occupies."""
    result: Lists = defaultdict(set)
    for row in train:
        for x, y in pairwise(row):
            result[x].add("-" + y)
            result[y].add("+" + x)
    return result


def votes(col: Lists, pair: Edge, words: set[str], mob: Lists | None) -> dict[str, int]:
    """Cast one vote per noun using its last sign or its other positions."""
    a, b = (col[x] for x in pair)

    def features(w: str) -> set[str]:
        return mob.get(w, set()) if mob is not None else {part(w, -1)}

    ca, cb = (Counter(f for w in group for f in features(w)) for group in (a, b))
    delta = margins(ca, cb, len(a), len(b))
    return {w: sign(sum(sign(delta.get(f, 0)) for f in features(w))) for w in words}


def agreement(train: Rows, nouns: Lists, known: set[str]) -> Iterator[Values]:
    """Swap the same two nouns between simple and interrupted subjects."""
    near, far = column(train, -1), column(train, -4)
    for pair in VERBS:
        seen = set().union(*(c[x] for x in pair for c in (near, far)))
        seen.update(nouns["NN"] & nouns["NNS"])
        one, many = (
            sorted(nouns[t] - seen, key=lambda w: sha256(w.encode()).digest())
            for t in ("NN", "NNS")
        )
        pairs = list(zip(one, many, strict=False))
        words = {w for p in pairs for w in p}
        for mode, mob in (("mass", None), ("mobility", positions(train))):
            a, b = (votes(c, pair, words, mob) for c in (near, far))
            for subset, items in (
                ("all", pairs),
                ("same", [p for p in pairs if p[0][-1] == p[1][-1]]),
                ("new", [p for p in pairs if known.isdisjoint(p)]),
            ):
                simple = [a[x] - a[y] for x, y in items]
                distant = [b[x] - b[y] for x, y in items]
                both = [v - u for u, v in zip(simple, distant, strict=True)]
                yield (
                    *pair,
                    mode,
                    subset,
                    *(
                        n
                        for group in (simple, distant, both)
                        for n in counts(map(sign, group))
                    ),
                )


def panels() -> Iterator[tuple[str, int, str, Rows, Rows]]:
    """Keep folds and inventories identical to the earlier comparison."""
    for panel in data.MAIN:
        for i in SAMPLES:
            for natural in (True, False):
                yield (
                    "natural" if natural else "matched",
                    i,
                    panel,
                    *divide(i, panel, natural=natural),
                )
        for key in (panel, "j" + panel[1]):
            train, held = data.divide(data.SOURCE, key)
            yield (
                "eva" if key == panel else "joined",
                -1,
                key,
                data.lines(train),
                data.lines(held),
            )


def evaluate(
    col: Lists, observed: Lists, checked: Lists | None, d: int, known: set[str]
) -> Iterator[Values]:
    """Choose pairs using only the training column and hold test neighbors fixed."""
    ranked = ranking(col, d)
    chosen = {pair: rank for rank, (_, pair) in enumerate(ranked[:10], 1)}
    if checked is not None:
        ranks = {pair: rank for rank, (_, pair) in enumerate(ranked, 1)}
        for pair in QUESTIONS[d]:
            chosen.pop(pair[::-1], None)
            chosen[pair] = ranks.get(pair, ranks.get(pair[::-1], 0))
    for pair, rank in chosen.items():
        score = str(-ranked[rank - 1][0]) if rank else "-"
        prefix = (d, *pair, rank, len(ranked), score)
        excluded = col[pair[0]] | col[pair[1]]
        targets = {w: observed.get(w, set()) - excluded for w in pair}
        yield (*prefix, "blind", *transfer(col, targets, pair, d, known))
        if checked is not None and pair in QUESTIONS[d]:
            graded = {w: checked.get(w, set()) - excluded for w in pair}
            yield (*prefix, "checked", *transfer(col, graded, pair, d, known))
        if 1 <= rank <= 10:
            yield (
                *prefix,
                "surrogate",
                *transfer(surrogate(col, pair, d), targets, pair, d, known),
            )


def main() -> None:
    """Save discovery and test counts separately."""
    tags = audit()
    records: list[Values] = []
    checks: list[Values] = []
    for layout, i, panel, train, held in panels():
        known = {w for row in train for w in row}
        natural = layout == "natural"
        test, nouns = grading(
            [
                r
                for e in samples()[i]
                if e.fold == data.MAIN.index(panel)
                for r in tags[e.doc]
            ]
            if natural
            else []
        )
        for d in (1, -1):
            records.extend(
                (layout, i, panel, *row)
                for row in evaluate(
                    column(train, d),
                    column(held, d),
                    test if natural else None,
                    d,
                    known,
                )
            )
        if natural:
            checks.extend((i, panel, *row) for row in agreement(train, nouns, known))
    fields = " ".join(
        f"{edge}_{origin}_{subset}_{measure}"
        for edge in ("inner", "outer")
        for origin in ("x", "y")
        for subset in ("all", "new")
        for measure in ("wins", "ties", "n")
    )
    save(
        RESULTS / "contrasts.tsv",
        "layout sample panel offset x y rank eligible training test x_signs y_signs "
        + fields,
        records,
    )
    save(
        RESULTS / "agreement.tsv",
        "sample panel x y rule subset simple_wins simple_ties simple_n far_wins far_ties far_n both_wins both_ties both_n",
        checks,
    )


if __name__ == "__main__":
    main()
