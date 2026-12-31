"""Hide the direct response to a visible change and try two-step paths."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.utterances.changes import load
from ai.training.utterances.measure import cases, predictions, sources
from ai.training.utterances.observe import workspace
from ai.training.utterances.run import Changes, Openings, spell
from ai.training.utterances.study import panel

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.utterances.observe import Words
    from ai.training.utterances.run import Pair

type Graph = dict[tuple[int, int], dict[int, int]]


def paths(edges: Graph, x: int, y: int, u: int) -> Iterator[tuple[int, int]]:
    """Yield the intermediate and final response for each eligible middle Mass."""
    for middle, w in edges.get((x, u), {}).items():
        if middle in {x, y}:
            continue
        v = edges.get((middle, w), {}).get(y)
        if v is not None:
            yield w, v


def majority(counts: Counter[int]) -> int:
    """Require a repeated strict majority, using zero for no evidence."""
    if counts:
        v, n = counts.most_common(1)[0]
        if n >= 2 and 2 * n > counts.total():
            return v
    return 0


class Options(NamedTuple):
    """Test repeated majorities through unchanged and changed middle words."""

    indirect: int
    fixed: int
    twice: int


def conclusions(edges: Graph, x: int, y: int, u: int) -> Options:
    """Compare all paths with paths using both or only one response change."""
    pairs = list(paths(edges, x, y, u))
    return Options(
        majority(Counter(v for _, v in pairs)),
        majority(Counter(v for w, v in pairs if w in {u, v})),
        majority(Counter(v for w, v in pairs if w not in {u, v})),
    )


class Bridges:
    """Memoize only the exact answers obtainable without the specified edge."""

    def __init__(self, edges: Graph) -> None:
        """Share immutable evidence across queries."""
        self.edges = edges
        self.incoming: dict[Pair, dict[int, int]] = defaultdict(dict)
        self.responses: dict[Pair, set[int]] = defaultdict(set)
        for (x, u), moves in edges.items():
            for y, v in moves.items():
                self.incoming[(y, u)][x] = v
                self.responses[(x, y)].add(v)
        self.known: dict[tuple[int, int, int], Options] = {}

    def infer(self, x: int, y: int, u: int) -> Options:
        """Check each direction separately for reciprocal conclusions."""
        if (x, y, u) not in self.known:
            prior = conclusions(self.edges, x, y, u)
            accepted = list(prior)
            for i, v in enumerate(prior):
                if not v or v == u or conclusions(self.edges, y, x, v)[i] != u:
                    accepted[i] = u
            self.known[(x, y, u)] = Options(*accepted)
        return self.known[(x, y, u)]

    def controls(self, x: int, y: int, u: int) -> dict[str, int]:
        """Omit one step, or require only a shared middle origin and no shared response."""
        left = self.edges.get((x, u), {})
        right = self.incoming.get((y, u), {})
        alternatives = {
            "left": Counter(v for z, v in left.items() if z != y and v != u),
            "right": Counter(v for z, v in right.items() if z != x and v != u),
            "origin": Counter(
                v
                for z in left
                if z != y
                for v in self.responses.get((z, y), ())
                if v != u
            ),
        }
        return {
            rule: max(values, key=lambda w, values=values: (values[w], -w), default=u)
            for rule, values in alternatives.items()
        }

    def answers(self, pair: Pair, source: Words) -> dict[str, Words]:
        """Ask for a replacement without knowing if direct evidence exists."""
        options = [self.infer(*pair, u) for u in source]
        answers = {
            name: tuple(o[i] for o in options) for i, name in enumerate(Options._fields)
        }
        controls = {name: list(source) for name in ("left", "right", "origin")}
        for i, (u, o) in enumerate(zip(source, options, strict=True)):
            if u != o.indirect:
                for name, v in self.controls(*pair, u).items():
                    controls[name][i] = v
        return {**answers, **{name: tuple(row) for name, row in controls.items()}}


def root(book: Index, row: int, prefix: Words) -> Pair:
    """Identify the only changed opening position."""
    start = book.starts[row]
    (pivot,) = (
        (book.text[start + i], v)
        for i, v in enumerate(prefix)
        if book.text[start + i] != v
    )
    return pivot


def compare(total: Counter[str], answer: str, prior: str, goal: str) -> None:
    """Count responses and exact changes against a fixed alternative."""
    total["n"] += 1
    total["changed"] += answer != prior
    total["base"] += prior == goal
    total["hit"] += answer == goal
    total["gain"] += answer == goal and prior != goal
    total["loss"] += answer != goal and prior == goal


def walk(data: Path, folder: Path) -> None:
    """Check moving the origin again after a change, also across owners."""
    wanted = {int(r["row"]) for r in predictions(folder / "test-4.tsv") if r["row"]}
    attributions = sources(data, wanted)
    totals: dict[str, Counter[str]] = defaultdict(Counter)
    for q, r in cases(folder, panel("test", 4), "test-4", earlier=False):
        if r["row"]:
            origin = attributions[int(r["row"])]
            labels = ["covered"]
            if q.owner != origin.owner and r"\N" not in {q.owner, origin.owner}:
                labels.append("different")
                if abs(origin.uid - q.uid) >= 100:
                    labels.append("different and far")
            if q.owner == "CK":
                labels.append("CK target")
            for label in labels:
                compare(totals[label], r["walk"], r["oneway"], q.target)
    for name, stats in totals.items():
        print(folder, "walk", name, dict(stats))


def forced() -> None:
    """Keep source selection independent of direct evidence in the earliest rule."""
    data, folder = workspace(without_ck=False)
    book = Index(data / "index")
    items = panel("test", 4)
    changes = Changes(load("after"), {}, {})
    bridges = Bridges(changes.edges)
    prompts = [tuple(book.encode(q.prompt.split())) for q in items]
    corpus = Openings(book, prompts, 4)
    totals: dict[str, Counter[str]] = defaultdict(Counter)
    records = cases(folder, items, "test-4", earlier=False)
    with (folder / "indirect.tsv").open("w", encoding="utf-8") as stream:
        for prefix, (q, r) in zip(prompts, records, strict=True):
            if not r["row"]:
                continue
            first = min(corpus.rows(prefix), key=lambda s: s.row)
            if spell(book, first.ending) != r["early_copy"]:
                raise ValueError("Changed earliest source")
            for name, n, base in (
                ("main", int(r["row"]), r["copy"]),
                ("early", first.row, r["early_copy"]),
            ):
                source = tuple(book.encode(base.split()))
                pair = root(book, n, prefix)
                outputs = bridges.answers(pair, source)
                for rule, words in outputs.items():
                    answer = spell(book, words)
                    compare(totals[name + " " + rule], answer, base, q.target)
                    if answer == q.target and base != q.target:
                        print(
                            q.uid,
                            n,
                            name,
                            rule,
                            q.prompt,
                            base,
                            answer,
                            sep="\t",
                            file=stream,
                        )
    for label, summary in totals.items():
        print(label, dict(summary))


if __name__ == "__main__":
    for excluded in (False, True):
        walk(*workspace(without_ck=excluded))
    forced()
