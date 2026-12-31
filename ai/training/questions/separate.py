"""Hold the opening fixed and change just one internal Mass or its position."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple, override

from ai.training.corpus.encyclopedia import tokenize
from ai.training.corpus.tatoeba import DEST, SPLITS, words
from ai.training.questions.conditions import Restrictions
from ai.training.questions.discover import PREFIX, rows
from ai.training.questions.families import Family, read
from ai.training.questions.family import FamilyStudy, fold
from ai.training.questions.panel import HERE, WORK, Item, eligible, evaluate, priority
from ai.training.questions.replicate import label
from ai.training.questions.run import Observations
from ai.training.questions.study import Writer, predict

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.questions.panel import Words

type Counts = dict[str, Counter[str]]
type Pair = tuple[Item, Item]


def align(extensions: dict[str, str], openings: set[Words]) -> tuple[Counts, Counts]:
    """Find separate X in statements and insertable Y in questions."""
    shorter = {v: k for k, v in extensions.items()}
    observed = set()
    for seq, _ in rows(".", "full"):
        for i in range(1, min(PREFIX + 1, len(seq) - 1)):
            if seq[i] in shorter:
                observed.add((seq[:i], shorter[seq[i]], seq[i + 1 :]))
    separate: Counts = defaultdict(Counter)
    for seq, _ in rows(".", "full"):
        for i in range(1, min(PREFIX + 1, len(seq) - 2)):
            h = seq[i]
            if h in extensions and (seq[:i], h, seq[i + 2 :]) in observed:
                separate[seq[i + 1]][h] += 1
    questions = {seq for seq, _ in rows("?", "full") if seq[0] in extensions}
    inserted: Counts = defaultdict(Counter)
    for seq in questions:
        for j in range(2, min(PREFIX + 2, len(seq) - 1)):
            if seq[1:j] in openings and seq[:j] + seq[j + 1 :] in questions:
                inserted[seq[j]][seq[0]] += 1
    return separate, inserted


def ranked(counts: Counts) -> list[str]:
    """Prefer more distinct initial words, then more examples and alphabetical order."""
    return sorted(counts, key=lambda x: (-len(counts[x]), -counts[x].total(), x))


class Discover(NamedTuple):
    """Retain the opening mover set, its expansion and a competing insertion."""

    heads: set[str]
    x: str
    y: str


def discover(book: Observations, tests: Restrictions) -> Discover:
    """Record support for the top ten words of each kind."""
    extensions = tests.extensions(book.mobile)
    joined, inserted = align(extensions, book.openings)
    with (HERE / "separate-counts.tsv").open("w", encoding="utf-8", newline="") as file:
        out = csv.writer(file, delimiter="\t", lineterminator="\n")
        out.writerow(("search", "word", "distinct", "total", "movers"))
        for kind, data in (("expansion", joined), ("insertion", inserted)):
            for m in ranked(data)[:10]:
                out.writerow(
                    (kind, m, len(data[m]), data[m].total(), " ".join(sorted(data[m])))
                )
    x, y = ranked(joined)[0], ranked(inserted)[0]
    if x == y:
        raise ValueError("Need two distinct candidate insertions")
    print("Leading spellings", x, y)
    return Discover(set(extensions), x, y)


def candidates(
    book: Observations, family: Family, evidence: Discover
) -> Iterator[Pair]:
    """Use earlier source texts only, inserting two alternatives in the same slot."""
    for name in ("family", "repeat"):
        with (WORK / f"full-{name}.tsv").open(encoding="utf-8", newline="") as src:
            for r in csv.DictReader(src, delimiter="\t"):
                if r["direction"] != "tell" or not r["uid"].isdecimal():
                    continue
                original = tuple(r["source"].split())
                seq = fold(original)
                if (
                    seq[0] not in evidence.heads
                    or len(seq) > 20
                    or evidence.x in seq
                    or evidence.y in seq
                    or label(seq, family) != family.roots.end
                ):
                    continue
                site = family.site(seq)
                if site is None:
                    raise ValueError("Missing family word")
                for p in range(min(PREFIX + 1, site), 1, -1):
                    if seq[1:p] in book.openings:
                        first = Item(
                            "a-" + r["uid"],
                            (*original[:p], evidence.x, *original[p:]),
                            r["owner"],
                            r["component"],
                        )
                        second = Item(
                            "b-" + r["uid"],
                            (*original[:p], evidence.y, *original[p:]),
                            r["owner"],
                            r["component"],
                        )
                        yield first, second
                        break


def controlled(
    book: Observations,
    family: Family,
    evidence: Discover,
    *,
    skip: set[str] | None = None,
    limit: int = 160,
) -> list[Pair]:
    """Rank eligible pairs, excluding all sequences in the corpus."""
    proposals = [
        p
        for p in candidates(book, family, evidence)
        if not skip or p[0].group not in skip
    ]
    index = {words(" ".join(q.text)): q.group for pair in proposals for q in pair}
    if len(index) != 2 * len(proposals):
        raise ValueError("Repeated intervention")
    seen = set()
    for split in SPLITS:
        with (DEST / f"{split}.txt").open(encoding="utf-8") as file:
            for row in file:
                key = words(row)
                if key in index:
                    seen.add(index[key])
    parts: dict[str, list[Pair]] = defaultdict(list)
    for a, b in proposals:
        if a.group not in seen:
            kind = (
                "addition"
                if a.text[0].casefold() in (book.ends | {book.add})
                else "movement"
            )
            parts[kind].append((a, b))
    selected = []
    print("Generated", len(proposals), "excluded", len(seen))
    for key in ("movement", "addition"):
        keep = sorted(parts[key], key=lambda pair: priority("internal/" + pair[0].uid))
        print(key, len(keep), "take", limit)
        if len(keep) < limit:
            raise ValueError("Insufficient interventions")
        selected.extend(keep[:limit])
    return selected


def authored(family: Family) -> Iterator[Pair]:
    """Validate the identical words, opening and displacement across a named Mass."""
    # These constraints are solely on the authored evaluation. The writer
    # receives the row without any marker, requested position or answer.
    markers = ("didn't", "not", "don't", "without")
    lines = (HERE / "location.tsv").read_text(encoding="utf-8").splitlines()
    if len(lines) != 80:
        raise ValueError("Missing authored pairs")
    w = family.roots.end
    for n, line in enumerate(lines):
        m = markers[n // 20]
        first, second = (tuple(tokenize(q).split()) for q in line.split("\t"))
        a, b = fold(first), fold(second)
        if not (
            eligible(a)
            and eligible(b)
            and a[:2] == b[:2]
            and a[-1] == b[-1] == "?"
            and a.count(w) == b.count(w) == a.count(m) == b.count(m) == 1
            and label(a, family) == label(b, family) == w
            and a.index(w) < a.index(m)
            and b.index(w) > b.index(m)
            and [x for x in a if x != w] == [x for x in b if x != w]
        ):
            raise ValueError(f"Invalid pair {n}")
        group = f"author-{n}"
        yield Item("a-" + group, first, m, group), Item("b-" + group, second, m, group)


def mix(pairs: list[Pair]) -> list[Item]:
    """Hide pair membership and keep corresponding inputs with different writers."""
    blocks: list[list[Item]] = [[], []]
    for a, b in pairs:
        i = priority("internal/side/" + a.uid)[0] % 2
        blocks[i].append(a)
        blocks[1 - i].append(b)
    return [
        q
        for block in blocks
        for q in sorted(block, key=lambda q: priority("internal/file/" + q.uid))
    ]


def expand(
    seq: Words, book: Observations, evidence: Discover, *, also_y: bool = False
) -> Words:
    """Put the initial mover before its separate expansion after an observed opening."""
    if not seq or seq[0] not in evidence.heads:
        return ()
    for i in range(2, min(PREFIX + 2, len(seq) - 2)):
        if (seq[i] == evidence.x or (also_y and seq[i] == evidence.y)) and seq[
            1:i
        ] in book.openings:
            return (*seq[1:i], seq[0], *seq[i:-1], ".")
    return ()


def other_form(seq: Words, base: Words, f: Family) -> Words:
    """Offer the same exchange if the original Mass survives alone."""
    i = f.site(seq)
    j = f.site(base)
    if i is None or j is None or seq[i] != base[j]:
        return base
    root, ending = f.parts[base[j]]
    u, v, w = f.roots
    if root == u:
        return base
    other = (v if root == w else w) + ending
    if other not in f.parts:
        return base
    return (*base[:j], other, *base[j + 1 :])


class Compare(Writer):
    """Check an existing decision and the extra formulation with a separate Mass."""

    def __init__(
        self, sample: list[Item], evidence: Discover, tests: Restrictions
    ) -> None:
        """Use the earlier training and prior arrangements without the target answers."""
        self.writer = FamilyStudy([fold(q.text) for q in sample])
        self.evidence = evidence
        self.tests = tests

    def exchange(self, seq: Words, base: Words) -> Words:
        """Offer the same exchange if the original Mass survives alone."""
        return other_form(seq, base, self.tests.family)

    @override
    def outputs(self, words: Words) -> dict[str, Words]:
        """Vary the restoration and the additional family choice separately."""
        seq = fold(words)
        old = self.writer.outputs(seq)
        frozen = self.tests.choices(seq, old["base"], old["swap"])["realigned"]
        book = self.writer.writer.book
        base = expand(seq, book, self.evidence) or old["base"]
        extra = expand(seq, book, self.evidence, also_y=True) or old["base"]
        force = self.tests.choices(seq, extra, self.exchange(seq, extra))["realigned"]
        swap = self.exchange(seq, base)
        choices = self.tests.choices(seq, base, swap)
        anywhere = base
        site = self.tests.family.site(base)
        if site is not None and swap != base:
            p, _ = self.tests.family.parts[base[site]]
            condition = self.tests.table["realigned"][(base[-1], p)]
            if condition.required and condition.anchors.isdisjoint(base):
                anywhere = swap
        return {
            "old_keep": old["base"],
            "old_swap": old["swap"],
            "frozen": frozen,
            "keep": base,
            "swap": swap,
            "head": choices["head"],
            "anywhere": anywhere,
            "first": choices["first"],
            "forced": force,
            "realigned": choices["realigned"],
        }


def main() -> None:
    """Produce the sheets and scores using independent writing assignments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    args = parser.parse_args()
    book = Observations("full")
    f = Family(read(), book.usage)
    tests = Restrictions(f)
    evidence = discover(book, tests)
    sample = mix([*controlled(book, f, evidence), *authored(f)])
    if not args.collect:
        predict(sample, Compare(sample, evidence, tests), WORK / "full-separate.tsv")
    evaluate("separate", sample, collect=args.collect, blind_ids=True)


if __name__ == "__main__":
    main()
