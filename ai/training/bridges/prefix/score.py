"""Compare predictions on the very same openings, including unanswerable ones."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.compare import edge, partner
from ai.training.bridges.meaning import collect
from ai.training.bridges.prefix.align import Archive
from ai.training.bridges.prefix.requests import source, tasks
from ai.training.bridges.prefix.write import Prompt, path
from ai.training.bridges.readings import displays
from ai.training.bridges.sets import read

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.bridges.prefix.align import Tail
    from ai.training.bridges.prefix.requests import Request
    from ai.training.bridges.sets import Words

HORIZONS = (1, 2, 3, 6)


class Scored(NamedTuple):
    """Separate prefix-defined conditions from information about the withheld text."""

    query: Request
    extend: int
    panels: tuple[str, ...]
    expected: Tail
    guesses: dict[str, Tail]

    def hits(self, n: int) -> Counter[str]:
        """Keep one result per passage, with twice the weight for one suggestion."""
        right: Counter[str] = Counter()
        for name, words in self.guesses.items():
            right[name] = 2 * int(words[:n] == self.expected[:n])
        for rule in ("boost", "align", "concur", "swap"):
            right[rule + "other"] = (right[rule + "1"] + right[rule + "2"]) // 2
        return right


def uses(
    q: Request, g: Words, votes: dict[tuple[int, int], tuple[str, str]]
) -> tuple[bool, bool]:
    """Distinguish an attested donor from prior evidence for the same Meaning."""
    learned = partner(g.winner, q.last)
    return bool(q.support[learned]), votes[edge(q.last, learned)] == ("S", "S")


def verify(
    archive: Archive, q: Request, prompt: Prompt, line: str
) -> tuple[int, Tail, dict[str, Tail]]:
    """Keep only predictions for exactly the requested opening."""
    row, cut, data, length, responses = json.loads(line)
    if (row, cut, *map(tuple, data)) != (q.row, q.cut, *prompt):
        raise ValueError("Changed prompt")
    expected = {"earlier", "last", "keep", "backward"}
    expected.update(
        k + v
        for k in ("align", "boost", "concur", "swap")
        for v in ("0", "1", "2", "all")
    )
    if responses.keys() != expected or any(
        not tail or 0 in tail[:-1] or len(tail) > 6 or (tail[-1] and len(tail) != 6)
        for tail in responses.values()
    ):
        raise ValueError("Missing or truncated continuation")
    z = tuple(archive.table.encode(q.actual))
    if len(q.actual) < 12:
        z = (*z, 0)
    return length, z, {k: tuple(v) for k, v in responses.items()}


def records(corpus: str, split: str, stats: Counter[str]) -> Iterator[Scored]:
    """Verify every row, cut and origin against the visible text."""
    archive = Archive.open()
    t = archive.table
    groups = read()
    votes = collect(list(displays()), "uses")
    items = tasks(source(corpus), split, stats)
    pairs: set[tuple[str, ...]] = set()
    with path(corpus, split).open(encoding="utf-8") as output:
        for q, line in zip(items, output, strict=True):
            p = Prompt.make(archive, groups[q.group], q.last, q.words)
            length, z, responses = verify(archive, q, p, line)
            shared, same = uses(q, groups[q.group], votes[q.group])
            panels = tuple(
                name
                for name, keep in (
                    ("all", True),
                    ("any", max(q.support) > 0),
                    ("learned", shared),
                    ("three", sum(n > 0 for n in q.support) == 3),
                    ("approved", shared and same),
                    ("others", shared and not same),
                    ("earlier", length > 0),
                    ("once", q.words[-2:] not in pairs),
                    ("letters", bool(q.actual and q.actual[0].isalpha())),
                    ("unknown", z[0] == -1),
                    ("novel", not t.contains((p.visible[-1], z[0])) if z[0] else False),
                )
                if keep
            )
            pairs.add(q.words[-2:])
            yield Scored(q, length, panels, z, responses)


def compare(corpus: str, split: str) -> None:
    """Show hits, paired reversals, exposure, and clustering by held-out book."""
    totals: dict[tuple[int, str], Counter[str]] = defaultdict(Counter)
    bybook: dict[tuple[int, str, str], Counter[str]] = defaultdict(Counter)
    amount: Counter[tuple[int, str]] = Counter()
    lengths: Counter[int] = Counter()
    changes: dict[tuple[str, str, str], Counter[str]] = defaultdict(Counter)
    stats: Counter[str] = Counter()
    for q in records(corpus, split, stats):
        lengths[q.extend] += 1
        for n in HORIZONS:
            if len(q.expected) < n:
                continue
            metrics = q.hits(n)
            for name in q.panels:
                amount[(n, name)] += 1
                totals[(n, name)].update(metrics)
                bybook[(n, name, q.query.source)].update(metrics)
                if n > 1:
                    continue
                for a, b in (
                    ("earlier", "last"),
                    ("earlier", "backward"),
                    ("swap0", "earlier"),
                    ("boost0", "last"),
                    ("align0", "earlier"),
                    ("align0", "last"),
                    ("concur0", "earlier"),
                ):
                    side = changes[(name, a, b)]
                    side["changed"] += q.guesses[a][0] != q.guesses[b][0]
                    side["gain"] += metrics[a] > metrics[b]
                    side["loss"] += metrics[a] < metrics[b]
    print(dict(stats), dict(lengths))
    names = [k for k in totals[(1, "all")] if not k.endswith(("1", "2"))]
    print("length panel n", *names)
    for (n, panel), row in sorted(totals.items()):
        print(n, panel, amount[(n, panel)], *(f"{row[k] / 2:g}" for k in names))
    for (panel, a, b), counts in sorted(changes.items()):
        scores = [
            v[a] - v[b]
            for (n, name, _), v in bybook.items()
            if n == 1 and name == panel
        ]
        print(
            panel,
            a,
            b,
            dict(counts),
            "books",
            sum(i > 0 for i in scores),
            sum(i == 0 for i in scores),
            sum(i < 0 for i in scores),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", default="dev", choices=("dev", "test"))
    parser.add_argument("--corpus", default="pg19")
    opts = parser.parse_args()
    compare(opts.corpus, opts.split)
