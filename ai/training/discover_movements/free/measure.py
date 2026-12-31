"""Compare each learned next position with direct completion in the same sources."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.prefix.index import HERE
from ai.training.bridges.tables import PG, Books
from ai.training.completion.index import Index
from ai.training.completion.positions import next_mass
from ai.training.discover_movements.free.events import Evidence, Positions
from ai.training.discover_movements.mine import DATA
from ai.training.discover_movements.write import majority

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.discover_movements.free.events import Follow, Open
    from ai.training.discover_movements.mine import Words

NONE = "\0"
type Guesses = dict[str, str]


def after(table: Index, c: Words) -> Counter[str]:
    """Require a single witness for the entire final Collection."""
    words = table.encode(c)
    width = min(len(words), 3)
    counts: Counter[str] = Counter()
    for pos in table.witnesses(words, width):
        if (
            width == len(words)
            or list(table.text[pos + 1 - len(words) : pos + 1]) == words
        ):
            counts[table.words[table.text[pos + 1]]] += 1
    return counts


def direct(table: Index, keys: set[Open]) -> dict[Open, Guesses]:
    """Query all observed Masses, retaining the cut and visible words."""
    requested: dict[str, set[int]] = defaultdict(set)
    endings = {c: after(table, c) for c in {z for _, z in keys}}
    for a, c in keys:
        requested[a].add(len(c) + 1)
    raw: dict[tuple[str, int], Counter[str]] = {}
    for a, dist in requested.items():
        counts: dict[int, Counter[int]] = {d: Counter() for d in dist}
        text = table.text
        offsets = range(1, max(dist) + 1)
        for pos in table.witnesses(table.encode([a]), 1):
            for j in offsets:
                z = text[pos + j]
                if j in dist:
                    counts[j][z] += 1
                if not z:
                    break
        for d, hist in counts.items():
            raw[(a, d)] = Counter({table.words[i]: m for i, m in hist.items()})
    out = {}
    for a, c in sorted(keys):
        found = next_mass(table, table.encode([a, *c])).get("nearest")
        u = raw[(a, len(c) + 1)]
        v = endings[c]
        joint = Counter({x: v[x] * u[x] for x in v if u[x]})
        out[(a, c)] = {
            "nearest": table.words[found] if found is not None else NONE,
            "suffix": majority(v) if v else NONE,
            "offset": majority(u) if u else NONE,
            "both": majority(joint or v) if v else NONE,
        }
    return out


class Library(NamedTuple):
    """Visible sources and the resulting earlier order of the same pieces."""

    evidence: Evidence
    text: dict[str, Index]
    supports: dict[str, Follow]
    seen: set[Open]

    @classmethod
    def prepare(cls, *, pilot: bool) -> Library:
        """Keep Tatoeba and, on the main panel, the first books before the cut."""
        info = Evidence.build()
        indexes = {"utterance": Index(DATA / "index")}
        if not pilot:
            indexes["book"] = Index(HERE)
        prior: dict[str, Follow] = {}
        seen = set()
        for name, idx in indexes.items():
            old, adjacent = Positions(idx, info).passages()
            prior[name] = old
            seen.update(adjacent)
        return cls(info, indexes, prior, seen)

    def predict(self, keys: set[Open]) -> dict[Open, Guesses]:
        """Hold the decisions constant across every occurrence of a prompt."""
        prior = majority(sum(self.evidence.second.values(), Counter()))
        out = {
            (a, c): {
                "leading": self.evidence.origins[a],
                "final": majority(self.evidence.second[c]),
                "common": prior,
            }
            for a, c in keys
        }
        for source, index in self.text.items():
            observations = direct(index, keys)
            for k, v in observations.items():
                out[k].update({source + "_" + name: x for name, x in v.items()})
        return out

    def subjects(self, key: Open) -> Counter[Words]:
        """Offer the Masses formerly between these two pieces in the same order."""
        return sum((q.get(key, Counter()) for q in self.supports.values()), Counter())


def partitions(lib: Library, key: Open) -> Iterator[str]:
    """Choose all subsets before any inspection of the continuation."""
    a, c = key
    x = lib.evidence.origins[a]
    v = lib.evidence.second[c]
    prior = lib.subjects(key)
    yield "unseen"
    if prior:
        yield "earlier"
    if v[x]:
        yield "shared"
        if prior:
            yield "both"
        if v.total() == v[x]:
            yield "only"
    else:
        yield "different"
    if x != majority(v):
        yield "disagree"
    if x in {"to", "for"}:
        yield "first_two"


def openings(lib: Library, *, pilot: bool) -> tuple[Index, dict[int, Open]]:
    """Use each eligible reading once, ignoring all future tokens."""
    if pilot:
        test = Index(HERE)
        minimum = 2
    else:
        test = Index(PG / "index")
        books = Books.find(test)
        minimum = books.starts[books.cut]
    visible = Positions(test, lib.evidence).visible(minimum)
    total = len(test.text) - minimum - (len(test.starts) - test.row(minimum) - 1)
    print(
        "available",
        total,
        "eligible cuts",
        len(visible),
        "types",
        len(set(visible.values())),
        flush=True,
    )
    return test, {k: v for k, v in visible.items() if v not in lib.seen}


def continuations(key: Open, lib: Library, guesses: Guesses) -> dict[str, Words]:
    """Attempt a longer answer where the observed order a B C supplies a B."""
    offered = lib.subjects(key)
    if not offered:
        return {}
    a, c = key
    b = min(offered, key=lambda word: (-offered[word], word))
    out: dict[str, Words] = {"reordered": (guesses["leading"], *b)}
    for source, idx in lib.text.items():
        prompt = idx.encode([a, *c])
        answer = [guesses[source + "_nearest"]]
        while len(answer) <= len(b) and answer[-1] not in {"", NONE}:
            prompt.extend(idx.encode([answer[-1]]))
            z = next_mass(idx, prompt).get("nearest")
            answer.append(idx.words[z] if z is not None else NONE)
        out[source] = tuple(answer)
    return out


def success(index: Index, cut: int, answer: Words, width: int) -> bool:
    """Match all requested words within one paragraph, counting END as a stop."""
    return (
        len(answer) == width
        and "" not in answer[:-1]
        and list(index.text[cut + 1 : cut + 1 + width]) == index.encode(answer)
    )


def by_book(
    books: Books,
    index: Index,
    spots: dict[int, Open],
    keys: set[Open],
    guesses: dict[Open, Guesses],
) -> None:
    """Give each represented book one vote and keep the first disagreements."""
    bins: dict[int, Counter[str]] = defaultdict(Counter)
    shown: set[tuple[str, bool]] = set()
    for cut in sorted(spots):
        k = spots[cut]
        if k not in keys:
            continue
        n = bisect_right(books.starts, cut) - 1
        wins = bins[n]
        wins["total"] += 1
        z = index.words[index.text[cut + 1]]
        for name, word in guesses[k].items():
            wins[name] += z == word
            if name == "book_nearest" and (z == word) != (z == guesses[k]["leading"]):
                tag = (name, z == word)
                if tag not in shown:
                    print("first", books.ids[n], cut, k, guesses[k]["leading"], word, z)
                    shown.add(tag)
    differences: dict[str, Counter[str]] = defaultdict(Counter)
    for counts in bins.values():
        for name, n in counts.items():
            if name in {"leading", "total"}:
                continue
            dif = counts["leading"] - n
            differences[name]["win" if dif > 0 else "tie" if dif == 0 else "loss"] += 1
    print("books", len(bins), {k: dict(v) for k, v in differences.items()})


def outcome(
    lib: Library, index: Index, spots: dict[int, Open], guesses: dict[Open, Guesses]
) -> None:
    """Inspect the actual next position for the first time during scoring."""
    counts: dict[Open, Counter[str]] = defaultdict(Counter)
    expanded: dict[Open, Counter[str]] = defaultdict(Counter)
    offered = {k: continuations(k, lib, v) for k, v in guesses.items()}
    for cut, k in spots.items():
        z = index.words[index.text[cut + 1]]
        counts[k][z] += 1
        other = offered[k]
        if other:
            width = len(other["reordered"])
            for name, answer in other.items():
                expanded[k][name] += success(index, cut, answer, width)
    for name in sorted({v for k in guesses for v in partitions(lib, k)}):
        some = {k: c for k, c in counts.items() if name in partitions(lib, k)}
        micro: Counter[str] = Counter()
        macro: dict[str, Fraction] = defaultdict(Fraction)
        for k, panel in some.items():
            micro["earlier"] += panel.total() if offered[k] else 0
            for method, n in expanded[k].items():
                micro["long_" + method] += n
            for method, w in guesses[k].items():
                micro[method] += panel[w]
                macro[method] += Fraction(panel[w], panel.total())
        print(name, len(some), sum(c.total() for c in some.values()), dict(micro))
        print(
            name,
            "per type",
            {k: round(100 * float(v) / len(some), 2) for k, v in macro.items()},
        )
        if "book" in lib.text and name in {"unseen", "shared", "earlier", "both"}:
            by_book(Books.find(index), index, spots, set(some), guesses)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    pilot = parser.parse_args().pilot
    library = Library.prepare(pilot=pilot)
    holdout, selected = openings(library, pilot=pilot)
    keys = set(selected.values())
    print("new", len(selected), "distinct", len(keys), flush=True)
    predictions = library.predict(keys)
    outcome(library, holdout, selected, predictions)
