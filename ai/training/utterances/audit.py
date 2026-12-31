"""Count distinct evidence, inspect new distances and trace changed endings."""

from __future__ import annotations

from array import array
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.utterances.changes import load
from ai.training.utterances.measure import absent, cases, sources
from ai.training.utterances.observe import DATA, OUT, records
from ai.training.utterances.study import panel

if TYPE_CHECKING:
    from collections.abc import Iterator
    from typing import TextIO

    from ai.training.utterances.measure import Attribution, Row
    from ai.training.utterances.study import Trial

type Exchange = tuple[int, int, int, int]


class Case(NamedTuple):
    """An emitted change with its original training source."""

    item: Trial
    row: Row
    method: str
    edits: list[tuple[Exchange, int]]


def selected(book: Index) -> Iterator[Case]:
    """Inspect the new words supplied in each pass separately."""
    for q, row in cases(OUT, panel("test", 4), "test-4", earlier=False):
        if not row["row"]:
            continue
        n, pos = int(row["row"]), int(row["at"])
        x = book.text[book.starts[n] + pos]
        y = book.ids[q.prompt.split()[pos]]
        old = book.encode(row["copy"].split())
        for method, base in (
            ("oneway", "copy"),
            ("bridge", "oneway"),
            ("walk", "oneway"),
        ):
            if row[base] == row[method]:
                continue
            changed = book.encode(row[method].split())
            first = book.encode(row[base].split())
            shifts = [
                ((x, y, w, v), 4 + i - pos)
                for i, (w, u, v) in enumerate(zip(old, first, changed, strict=True))
                if v != u
            ]
            yield Case(q, row, method, shifts)


class Provenance:
    """Independent counts of every majority's votes with contributor IDs."""

    def __init__(self) -> None:
        """Read the attribution files only for this post-generation analysis."""
        self.votes = load("after")
        self.duplicates: Counter[Exchange] = Counter()
        self.same: Counter[Exchange] = Counter()
        self.counts: Counter[Exchange] = Counter()
        self.owners: dict[Exchange, set[str]] = defaultdict(set)
        self.near: Counter[Exchange] = Counter()
        with (DATA / "train.ids").open(encoding="utf-8") as stream:
            self.ids: array[int] = array("I", map(int, stream))
        self.names = (DATA / "train.owners").read_text(encoding="utf-8").splitlines()

    def add(self, key: Exchange, a: int, b: int, *, repeat: bool) -> None:
        """Record the owner of each ordered vote and repeats of an unchanged word."""
        x, y, u, v = key
        vote = self.votes.get((x, y, u, 0))
        if vote and v == vote.word:
            self.counts[key] += 1
            self.duplicates[key] += repeat
            if u != v:
                self.same[key] += (
                    self.names[a] == self.names[b] and self.names[a] != r"\N"
                )
                self.near[key] += abs(self.ids[a] - self.ids[b]) < 10
                self.owners[key].update((self.names[a], self.names[b]))

    def report(self) -> None:
        """Compare unrestricted and reciprocal mappings with all groups counted."""
        total: dict[bool, Counter[str]] = defaultdict(Counter)
        for (x, y, u, _), vote in self.votes.items():
            key = (x, y, u, vote.word)
            if self.counts[key] != vote.count:
                raise ValueError("Changed number of witnesses")
            c = total[vote.symmetric()]
            if u == vote.word:
                c["unchanged"] += 1
                c["single pair"] += vote.count - self.duplicates[key] == 1
            else:
                c["changed"] += 1
                c["single owner"] += (
                    len(self.owners[key]) == 1 and r"\N" not in self.owners[key]
                )
                c["same throughout"] += self.same[key] == vote.count
                c["votes"] += vote.count
                c["same owner"] += self.same[key]
                c["ID difference <10"] += self.near[key]
        for flag, counts in total.items():
            print("reciprocal", flag, dict(counts))


def distances(book: Index, changes: list[Case]) -> dict[Exchange, set[int]]:
    """Look up even single, losing or reversed observations at the new distances."""
    needed: dict[Exchange, set[int]] = {
        key: set() for c in changes for key, _ in c.edits
    }
    seen: set[tuple[int, int, int]] = set()
    audit = Provenance()
    for a, b, i, j in records(OUT / "pairs"):
        left, right = book.starts[a], book.starts[b]
        x, y = book.text[left + i], book.text[right + i]
        if x == y:
            continue
        u, v = book.text[left + j], book.text[right + j]
        repeat = False
        if u == v:
            repeat = (a, b, u) in seen
            seen.add((a, b, u))
        for key in ((x, y, u, v), (y, x, v, u)):
            if key in needed:
                needed[key].add(j - i)
            audit.add(key, a, b, repeat=repeat)
    audit.report()
    return needed


def longest(book: Index, tail: str) -> int:
    """Measure the longest normalized stretch already seen in the same order."""
    terms = tail.split()[:-1]
    for size in range(len(terms), 0, -1):
        for i in range(len(terms) + 1 - size):
            if not absent(book, " ".join(terms[i : i + size])):
                return size
    return 0


def trace(
    case: Case,
    book: Index,
    credit: dict[int, Attribution],
    flags: tuple[bool, ...],
    stream: TextIO,
) -> None:
    """Keep individual output and attribution for each recovered or spoiled ending."""
    q, row, rule, edits = case
    origin = credit[int(row["row"])]
    print(
        rule,
        *map(int, flags),
        len(edits),
        q.uid,
        q.owner,
        origin.uid,
        origin.owner,
        book.words[edits[0][0][0]],
        q.prompt,
        row["copy"],
        row[rule],
        q.target,
        sep="\t",
        file=stream,
    )


def main() -> None:
    """Count full successes and failures, including unseen distances and reuse."""
    book = Index(DATA / "index")
    normal = Index(OUT / "normalized")
    changes = list(selected(book))
    gaps = distances(book, changes)
    credit = sources(DATA, {int(c.row["row"]) for c in changes})
    summary: dict[str, Counter[str]] = defaultdict(Counter)
    hist: Counter[int] = Counter()
    reuse: Counter[int] = Counter()
    with (OUT / "traces.tsv").open("w", encoding="utf-8") as out:
        for q, row, rule, edits in changes:
            c = summary[rule]
            base = "copy" if rule == "oneway" else "oneway"
            answer = row[rule]
            exact = answer == q.target
            fresh = absent(normal, answer)
            new_gap = all(delta not in gaps[key] for key, delta in edits)
            new_pair = all(not gaps[key] for key, _ in edits)
            c["changed"] += 1
            c["gain"] += exact
            c["loss"] += row[base] == q.target
            c["new gap"] += new_gap
            c["new gap exact"] += new_gap and exact
            c["new pair"] += new_pair
            c["new pair exact"] += new_pair and exact
            c["new tail exact"] += fresh and exact
            if rule == "walk" and exact:
                restored = all(old == new for (_, _, old, new), _ in edits)
                c["restored only"] += restored
                c["restored only with new tail"] += restored and fresh
            c["new gap and tail exact"] += new_gap and fresh and exact
            c["whole absent exact"] += exact and absent(normal, q.prompt + " " + answer)
            if rule == "oneway" and exact and fresh:
                hist[len(edits)] += 1
                reuse[len(answer.split()) - 1 - longest(normal, answer)] += 1
            if exact or row[base] == q.target:
                trace(
                    Case(q, row, rule, edits),
                    book,
                    credit,
                    (exact, fresh, new_gap, new_pair),
                    out,
                )
    for rule, c in summary.items():
        print(rule, dict(c))
    print("Number of changes on new successful tails", dict(hist))
    print("Length minus longest reused stretch", dict(reuse))


if __name__ == "__main__":
    main()
