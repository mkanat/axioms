"""Temporarily remove observed insertions, change the rest and replace the words."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple, override

from ai.training.corpus.encyclopedia import tokenize
from ai.training.corpus.tatoeba import DEST, SPLITS, words
from ai.training.questions.conditions import Restrictions
from ai.training.questions.confirm import Confirm, Openings, cut, moved
from ai.training.questions.discover import MIN_MOVE, PREFIX, rows
from ai.training.questions.families import Family, read
from ai.training.questions.family import EARLIER, fold
from ai.training.questions.panel import (
    HERE,
    WORK,
    Item,
    eligible,
    evaluate,
    pool,
    priority,
)
from ai.training.questions.run import Observations
from ai.training.questions.score import references
from ai.training.questions.separate import Discover, align, expand, mix, ranked
from ai.training.questions.study import predict

if TYPE_CHECKING:
    from ai.training.questions.panel import Words
    from ai.training.questions.separate import Counts, Pair


class Insertions(NamedTuple):
    """Compare broad and repeated evidence of the same insertion after different H."""

    openings: Openings
    broad: set[str]
    repeated: set[str]
    pairs: dict[str, tuple[str, str]]
    observations: Counts


def site(
    seq: Words, book: Observations, markers: set[str] | None, *, longest: bool = False
) -> int:
    """Test every possible opening before the next word and a nonempty tail."""
    offset = int(seq[-1] == "?")
    for i in range(offset + 1, min(offset + PREFIX + 1, len(seq) - 2)):
        if seq[offset:i] in book.openings and (markers is None or seq[i] in markers):
            if longest and any(
                seq[offset:j] in book.openings
                for j in range(i + 1, min(offset + PREFIX + 1, len(seq) - 1))
            ):
                continue
            return i
    return 0


def discover(book: Observations, tests: Restrictions) -> Insertions:
    """Use the previous two searches and keep repeated insertion evidence."""
    heads = tests.extensions(book.mobile)
    joined, data = align(heads, book.openings)
    x, y = ranked(joined)[0], ranked(data)[0]
    z = max(sorted(set(data) - {x, y}), key=lambda tok: data[tok].total())
    masses = Openings(Discover(set(heads), x, y), z)
    broad = {t for t, c in data.items() if t != x and len(c) >= MIN_MOVE}
    repeated = {
        t for t in broad if sum(n >= MIN_MOVE for n in data[t].values()) >= MIN_MOVE
    }
    with (HERE / "inserted.tsv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(("word", "heads", "repeated", "total", "active"))
        for t in sorted(broad):
            counts = data[t]
            writer.writerow(
                (
                    t,
                    len(counts),
                    sum(n >= MIN_MOVE for n in counts.values()),
                    counts.total(),
                    int(t in repeated),
                )
            )
    paired: dict[str, Counter[tuple[str, str]]] = defaultdict(Counter)
    for seq, _ in rows("?", "full"):
        if seq[0] not in book.ends:
            continue
        i = site((*seq, "?"), book, repeated)
        if i and i + 2 < len(seq) and seq[i + 1] in repeated:
            paired[seq[0]][(seq[i], seq[i + 1])] += 1
    print("Repeated positions", sorted(repeated), "joint uses", dict(paired))
    pairs = {h: max(sorted(c), key=c.__getitem__) for h, c in paired.items()}
    return Insertions(masses, broad, repeated, pairs, data)


def rank(q: Item) -> bytes:
    """Use fresh ID ordering for all natural inputs."""
    return priority("insertion/" + q.uid)


def unused() -> dict[str, list[Item]]:
    """Keep groups separate across panels, including the unspaced writing experiment."""
    used = {
        uid
        for s in (*EARLIER, "dev", "family", "repeat", "confirm")
        for uid in references(s)
    }
    reserved = HERE.parent / "movement_letters" / "separate.tsv"
    used.update(
        line.split("\t")[0]
        for line in reserved.read_text(encoding="utf-8").splitlines()
    )
    return {
        key: sorted((q for q in pool(part)[key] if q.uid not in used), key=rank)
        for key, part in (("tell", "test"), ("ask", "dev"))
    }


def interventions(
    queries: list[Item], book: Observations, markers: Insertions
) -> list[Pair]:
    """Insert the more frequent adjacent pair for H and its first Mass alone."""
    proposals: dict[str, list[Pair]] = defaultdict(list)
    for q in queries:
        seq = fold(q.text)
        h = seq[0]
        if h not in markers.pairs or len(seq) > 19 or not markers.broad.isdisjoint(seq):
            continue
        p = cut(seq, book)
        if not p:
            continue
        a, b = markers.pairs[h]
        first = (*q.text[:p], a, *q.text[p:])
        second = (*q.text[:p], a, b, *q.text[p:])
        proposals[h].append(
            (
                q._replace(uid="a-" + q.uid, text=first),
                q._replace(uid="b-" + q.uid, text=second),
            )
        )
    lookup = {
        words(" ".join(q.text)): q.group
        for batch in proposals.values()
        for pair in batch
        for q in pair
    }
    removed = set()
    for split in SPLITS:
        with (DEST / f"{split}.txt").open(encoding="utf-8") as src:
            for line in src:
                key = words(line)
                if key in lookup:
                    removed.add(lookup[key])
    selected = []
    for h in sorted(markers.pairs):
        usable = [pair for pair in proposals[h] if pair[0].group not in removed]
        print("progressive", h, len(proposals[h]), "usable", len(usable))
        if len(usable) < 80:
            raise ValueError("Insufficient eligible controls")
        selected.extend(usable[:80])
    return selected


def draw(book: Observations, markers: Insertions) -> list[Item]:
    """Use untouched natural inputs and separate paired writing blocks."""
    eligible = unused()
    originals = []
    for direction, items in eligible.items():
        active = []
        other = []
        for q in items:
            s = fold(q.text)
            if direction == "tell" and s[0] not in book.ends | {book.add}:
                continue
            if site(s, book, markers.broad):
                active.append(q)
            elif site(s, book, None):
                other.append(q)
        print(direction, len(active), "other", len(other))
        if len(active) < 423 or len(other) < 57:
            raise ValueError("Insufficient natural requests")
        originals.extend(active[:423] + other[:57])
    used = {q.group for q in originals}
    remaining = [q for q in eligible["tell"] if q.group not in used]
    paired = mix(interventions(remaining, book, markers))
    natural = sorted(originals, key=lambda q: priority("insertion/block/" + q.uid))
    result = []
    for k in (0, 1):
        block = natural[k * 480 : (k + 1) * 480] + paired[k * 160 : (k + 1) * 160]
        if len(block) != 640:
            raise ValueError("Unexpected paired sample")
        result.extend(sorted(block, key=lambda q: priority("insertion/file/" + q.uid)))
    return result


def remove(seq: Words, start: int, allowed: set[str] | None, *, once: bool) -> int:
    """Stop at the first unsupported Mass and leave a legal shorter input."""
    stop = start
    while (
        len(seq) - (stop - start) > 4
        and stop < len(seq) - 2
        and (allowed is None or seq[stop] in allowed)
    ):
        stop += 1
        if once:
            break
    return stop


def replace(
    seq: Words, start: int, stop: int, changed: Words, book: Observations
) -> Words:
    """Replace a removed run only when the same opening survived the change."""
    q = seq[-1] == "?"
    offset = int(q)
    target = start - 1 if q else start + 1
    if (
        not changed
        or changed[1 - offset : target] != seq[offset:start]
        or (not q and changed[0] not in book.mobile)
    ):
        return ()
    return (*changed[:target], *seq[start:stop], *changed[target:])


class Revisit(Confirm):
    """Try exposing the following word when a repeated insertion masks it."""

    def __init__(
        self, items: list[Item], markers: Insertions, tests: Restrictions
    ) -> None:
        """Preserve all learned spelling, expansion and conditional tests."""
        super().__init__(items, markers.openings, tests)
        self.markers = markers

    def base(self, s: Words) -> Words:
        """Apply the preceding selected procedure, before the family choice."""
        writer = self.writer.writer
        book = writer.book
        if s[-1] == "?":
            p = cut(s, book)
            if p and s[p] in self.masses.markers and s[0] in writer.moving:
                return moved(s, p)
            exposed = expand(s, book, self.evidence)
            if exposed:
                return exposed
        return writer.change(s)

    def restore(
        self,
        s: Words,
        default: Words,
        allowed: set[str] | None,
        *,
        once: bool = False,
        longest: bool = False,
    ) -> Words:
        """Keep the shared opening in place, shifting the word or words after it."""
        book = self.writer.writer.book
        q = s[-1] == "?"
        if q and s[0] not in book.ends | {book.add}:
            return default
        start = site(s, book, allowed, longest=longest)
        if not start:
            return default
        stop = remove(s, start, allowed, once=once)
        if stop <= start:
            return default
        shorter = (*s[:start], *s[stop:])
        return replace(s, start, stop, self.base(shorter), book) or default

    @override
    def outputs(self, words: Words) -> dict[str, Words]:
        """Compare one or more removals and the evidence licensing them."""
        s = fold(words)
        raw = self.base(s)
        marks = self.markers.repeated
        cases = {
            "earlier": raw,
            "any_word": self.restore(s, raw, None, once=True),
            "broad": self.restore(s, raw, self.markers.broad),
            "leading": self.restore(
                s, raw, {self.masses.evidence.y, self.masses.other}
            ),
            "longest": self.restore(s, raw, marks, longest=True),
            "once": self.restore(s, raw, marks, once=True),
            "repeated": self.restore(s, raw, marks),
        }
        return {
            name: self.tests.choices(s, x, self.exchange(s, x))["realigned"]
            for name, x in cases.items()
        }


def main() -> None:
    """Produce the writing panel or demonstrate the combined writer."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    parser.add_argument("sentences", nargs="*")
    args = parser.parse_args()
    book = Observations("full")
    tests = Restrictions(Family(read(), book.usage))
    markers = discover(book, tests)
    if args.sentences:
        examples = [
            Item(str(i), tuple(tokenize(t).split()), "", "")
            for i, t in enumerate(args.sentences)
        ]
        writer = Revisit(examples, markers, tests)
        for q in examples:
            print(" ".join(q.text))
            if not eligible(q.text):
                print("—")
                continue
            for rule, row in writer.outputs(q.text).items():
                if rule in {"earlier", "once", "repeated"}:
                    print(rule, " ".join(row) or "—")
        return
    cases = draw(book, markers)
    if not args.collect:
        predict(cases, Revisit(cases, markers, tests), WORK / "full-insert.tsv")
    evaluate("insert", cases, collect=args.collect, blind_ids=True)


if __name__ == "__main__":
    main()
