"""Audit the actual next positions with exposure and provenance held fixed."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.lexicon.opposites.continue_pairs import counts
from ai.training.lexicon.opposites.dictionary import load, reference
from ai.training.lexicon.opposites.exclude import EVENT, vocabulary
from ai.training.lexicon.opposites.measure import Pair, means
from ai.training.lexicon.opposites.readings import BALLOTS, matches, read
from ai.training.lexicon.opposites.screen import OUT

if TYPE_CHECKING:
    from collections.abc import Iterator

type Key = tuple[int, int]
type Groups = dict[str, dict[Key, int]]
type Row = dict[str, int]


def groups() -> Groups:
    """Use only the actual alternative spellings already present in the comparisons."""
    vocab = vocabulary()
    data = load(reference(vocab), vocab)
    out: Groups = defaultdict(dict)
    for t in data.questions("local"):
        for p in data.panels(t):
            if p in {"all", "one_sense", "one_frame", "balanced", "no_seed"}:
                out[p][(vocab[t.x].code, vocab[t.a].code)] = 1
                out[p][(vocab[t.x].code, vocab[t.s].code)] = 2
    for a, b in matches(read(BALLOTS)):
        out["triples"][(vocab[a.x].code, vocab[a.y].code)] = 1
        out["triples"][(vocab[b.x].code, vocab[b.y].code)] = 2
    return out


def rows(name: str) -> dict[Key, Row]:
    """Keep all eligible observed prompts before any answer restrictions."""
    out = {}
    with (OUT / (name + ".paired")).open() as f:
        columns = next(f).split()
        for line in f:
            d = dict(zip(columns, map(int, line.split()), strict=True))
            if d["present"] and d["absent"]:
                out[(d["gap"], d["x"])] = d
    return out


@dataclass
class Observed:
    """Record each eligible answer on the first use of a given X M on a document."""

    seen: Counter[Key] = field(default_factory=Counter)
    marked: Counter[Key] = field(default_factory=Counter)
    answers: Counter[tuple[int, int, int, bool]] = field(default_factory=Counter)

    def add(self, file: str, heads: set[int]) -> None:
        """Reset the document namespace on a new shard."""
        latest = {}
        with (OUT / file).open("rb") as f:
            while buf := f.read(65536 * EVENT.size):
                for doc, _, x, g, r, y in EVENT.iter_unpack(buf):
                    if x not in heads or latest.get((g, x)) == doc:
                        continue
                    latest[(g, x)] = doc
                    self.seen[(g, x)] += 1
                    self.marked[(g, x)] += bool(r)
                    self.answers[(g, x, y, bool(r))] += 1

    def verify(self, all_rows: dict[Key, Row]) -> None:
        """Reproduce both exposure totals without using any answer label."""
        for k, n in self.seen.items():
            m = self.marked[k]
            if 0 < m < n and (
                all_rows[k]["present"] != m or all_rows[k]["absent"] != n - m
            ):
                raise ValueError("Exposure mismatch")

    def audit(self, mapping: dict[Key, int]) -> dict[Key, Row]:
        """Interrogate the spelling after the prompt without changing any prediction."""
        heads = {x for x, _ in mapping}
        uses = {}
        for k, n in self.seen.items():
            g, x = k
            m = self.marked[k]
            if x in heads and 0 < m < n:
                uses[k] = {
                    "x": x,
                    "present": m,
                    "absent": n - m,
                    "a_present": 0,
                    "a_absent": 0,
                    "s_present": 0,
                    "s_absent": 0,
                }
        for (g, x, y, marker), n in self.answers.items():
            if (g, x) not in uses or (x, y) not in mapping:
                continue
            label = "a" if mapping[(x, y)] == 1 else "s"
            suffix = "_present" if marker else "_absent"
            uses[(g, x)][label + suffix] += n
        return uses


def choose(rows: list[Row], k: str) -> list[Pair]:
    """Compare next words holding the first word and interval distribution fixed."""
    return [
        Pair(d["x"], d["present"], d["absent"], d[k + "_present"], d[k + "_absent"])
        for d in rows
    ]


def conditional(rows: list[Row]) -> list[Pair]:
    """Restrict both denominators to stated links in a separate diagnostic."""
    out = []
    for d in rows:
        a = d["a_present"]
        b = d["a_absent"]
        n = a + d["s_present"]
        m = b + d["s_absent"]
        if n and m:
            out.append(Pair(d["x"], n, m, a, b))
    return out


def references(data: Observed, labels: Groups) -> Iterator[str]:
    """Keep tied outcomes and both the link and full denominators."""
    for name, mapping in labels.items():
        full = list(data.audit(mapping).values())
        for panel, subset in (
            ("all", full),
            ("ten", [d for d in full if min(d["present"], d["absent"]) >= 10]),
        ):
            if not subset:
                continue
            for kind in ("a", "s"):
                yield " ".join(
                    map(str, (name, panel, kind, *means(choose(subset, kind))))
                )
            if eligible := conditional(subset):
                yield " ".join(map(str, (name, panel, "given_link", *means(eligible))))


def concentration(source: dict[Key, Row]) -> Iterator[str]:
    """Remove the most frequent book prompts on the matched support of each source."""
    modes = counts()
    popularity = {
        k: modes[(2 * k[0], k[1])].total if (2 * k[0], k[1]) in modes else 0
        for k in source
    }
    order = sorted(source, key=lambda k: (-popularity[k], k))
    for omit in (0, 1, 10, 50):
        selected = [source[k] for k in order[omit * len(order) // 100 :]]
        for kind in ("joint", "inside", "near", "last", "other", "other_inside"):
            yield " ".join(
                map(
                    str,
                    (
                        "positions",
                        "drop" + str(omit),
                        kind,
                        *means(choose(selected, kind)),
                    ),
                )
            )


def run() -> None:
    """Audit vocabulary concentration and held-fixed lexical support after generation."""
    labels = groups()
    heads = {x for panel in labels.values() for x, _ in panel}
    with (OUT / "usage.txt").open("w") as f:
        print(
            "source comparison subset method origins x present absent hits expected mean_present mean_absent plus minus",
            file=f,
        )
        for name, files in (
            ("speech", ["turns.events"]),
            ("articles", [f"page{j:02}.events" for j in range(4)]),
        ):
            words = Observed()
            source = rows(name)
            for path in files:
                words.add(path, heads)
            words.verify(source)
            for block in (concentration(source), references(words, labels)):
                for line in block:
                    print(name, line, file=f)


if __name__ == "__main__":
    run()
