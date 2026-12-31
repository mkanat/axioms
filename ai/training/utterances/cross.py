"""Separate availability of aligned utterances from the changes they support."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.corpus.prepare import number
from ai.training.utterances.changes import load
from ai.training.utterances.matched import BOOKS, UTTERANCES, WORK
from ai.training.utterances.measure import absent
from ai.training.utterances.observe import MAX_WORDS, OUT
from ai.training.utterances.prose import prompts
from ai.training.utterances.run import Changes, Openings, spell
from ai.training.utterances.study import panel

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.utterances.observe import Words
    from ai.training.utterances.run import Source
    from ai.training.utterances.study import Trial

WIDTH = 4
type Counts = Counter[str]
type Key = tuple[str, str, str]


class Corpus(NamedTuple):
    """Pair the count table with its own vocabulary and positions."""

    book: Index
    changes: Changes

    @classmethod
    def read(cls, path: Path) -> Corpus:
        """Load only the original forward decisions."""
        return cls(Index(path / "index"), Changes(load("after", path), {}, {}))

    def apply(self, donor: Index, source: Source) -> str:
        """Use our table on a fixed source, translating codes by literal Mass."""
        old, new = self.book.encode([donor.words[source.old], donor.words[source.new]])
        result = []
        for w in source.ending:
            key = old, new, self.book.ids.get(donor.words[w], -1), 0
            vote = self.changes.after.get(key)
            result.append(self.book.words[vote.word] if vote else donor.words[w])
        return " ".join(result)


class Reply(NamedTuple):
    """Hold the donor row fixed and try each set of observations."""

    row: int
    copy: str
    local: str
    foreign: str


def agreement(utterances: Corpus, books: Corpus) -> Counts:
    """Compare every shared decision from the two training sets before testing."""
    matched: Counts = Counter()
    for (x, y, u, _), vote in utterances.changes.after.items():
        a, b, c = books.book.encode([utterances.book.words[w] for w in (x, y, u)])
        other = books.changes.after.get((a, b, c, 0))
        if not other:
            continue
        same = utterances.book.words[vote.word] == books.book.words[other.word]
        if vote.word != u and other.word != c:
            matched["both change"] += 1
            matched["same change"] += same
            if vote.symmetric() and other.symmetric():
                matched["both reciprocal"] += 1
                matched["same reciprocal"] += same
        elif vote.word != u:
            matched["only Tatoeba changes"] += 1
        elif other.word != c:
            matched["only book changes"] += 1
        else:
            matched["both keep"] += 1
    return matched


def reply(own: Corpus, other: Corpus, source: Source) -> Reply:
    """Supply the same positions to each table before any comparison."""
    return Reply(
        source.row,
        spell(own.book, source.ending),
        spell(own.book, own.changes.changed_tail(source)),
        other.apply(own.book, source),
    )


def offers(own: Corpus, other: Corpus, prefix: Words, openings: Openings) -> Reply:
    """Choose a single row without seeing the missing ending."""
    selection = own.changes.select(openings.rows(prefix))
    if selection is None:
        return Reply(-1, "", "", "")
    return reply(own, other, selection.chosen)


def outcomes(offer: Reply, target: str) -> Counts:
    """Evaluate both sets of changes and copying against the same text."""
    counts = Counter(n=1, offered=int(bool(offer.copy)), copy=int(offer.copy == target))
    both = offer.copy not in {offer.local, offer.foreign}
    counts["both change"] += both
    for label, text in (("local", offer.local), ("foreign", offer.foreign)):
        counts[label] += text == target
        counts[label + " first"] += text.split()[:1] == target.split()[:1]
        counts[label + " changed"] += text != offer.copy
        counts[label + " gains"] += text == target and offer.copy != target
        counts[label + " losses"] += text != target and offer.copy == target
        counts[label + " exact if both"] += both and text == target
    return counts


def opportunities(
    own: Corpus,
    other: Corpus,
    candidates: Iterator[Source],
    target: str,
    shared: Counter[Key] | None = None,
) -> Counts:
    """Inspect references only to measure opportunities after actual generation."""
    expected = tuple(own.book.encode(target.split()))
    shape = copied = possible = False
    nearest = None
    for source in candidates:
        if len(source.ending) != len(expected) or source.ending[-1] != expected[-1]:
            continue
        shape = True
        copied |= source.ending == expected
        possible |= own.changes.changed_tail(source) == expected
        if (not nearest or source.row < nearest.row) and sum(
            a != b for a, b in zip(source.ending, expected, strict=True)
        ) == 1:
            nearest = source
    stats = Counter(
        {
            "same length & mark": int(shape),
            "some copy": int(copied),
            "some local": int(possible),
        }
    )
    if nearest:
        fixed = reply(own, other, nearest)
        stats.update({"one away " + k: v for k, v in outcomes(fixed, target).items()})
        (gap,) = (
            i
            for i, (u, v) in enumerate(zip(nearest.ending, expected, strict=True))
            if u != v
        )
        old, correct = fixed.copy.split()[gap], target.split()[gap]
        local, foreign = fixed.local.split()[gap], fixed.foreign.split()[gap]
        both = old not in {local, foreign}
        if both and shared is not None:
            x, y = own.book.words[nearest.old], own.book.words[nearest.new]
            shared[(x, y, old)] += 1
        stats["both act at gap"] += both
        stats["agree at gap"] += both and local == foreign
        for name, term in (("local", local), ("foreign", foreign)):
            stats[name + " act at gap"] += term != old
            stats[name + " correct at gap"] += term == correct
            stats[name + " correct at shared gap"] += both and term == correct
    return stats


def matched(english: Index, books: Index) -> dict[str, list[Trial]]:
    """Equalize both test panels by length and punctuation after screening."""
    subsets: dict[str, dict[tuple[int, str], list[Trial]]] = {}
    for label, items in (
        ("tatoeba", panel("test", WIDTH)),
        ("pg19", prompts(WIDTH, english)),
    ):
        bins: dict[tuple[int, str], list[Trial]] = defaultdict(list)
        counts = Counter()
        for q in items:
            tail = q.target.split()
            length = WIDTH + len(tail) - 1
            if length > MAX_WORDS:
                counts["long"] += 1
            elif not absent(english, q.prompt + " " + q.target):
                counts["in Tatoeba"] += 1
            elif not absent(books, q.prompt + " " + q.target):
                counts["in PG training"] += 1
            else:
                counts["eligible"] += 1
                bins[(length, tail[-1])].append(q)
        print(label, dict(counts), flush=True)
        subsets[label] = bins
    result: dict[str, list[Trial]] = defaultdict(list)
    for key, group in sorted(subsets["tatoeba"].items()):
        n = min(len(group), len(subsets["pg19"][key]))
        print(*key, n)
        for label, bins in subsets.items():
            ordered = sorted(bins[key], key=lambda q: number("confirm " + q.prompt))
            result[label].extend(ordered[:n])
    return result


def compare(label: str, items: list[Trial], corpora: dict[str, Corpus]) -> None:
    """Compare complete recovery, coverage and changes with aligned rows fixed."""
    prefixes = {
        name: [tuple(c.book.encode(q.prompt.split())) for q in items]
        for name, c in corpora.items()
    }
    lookup = {
        name: Openings(c.book, prefixes[name], WIDTH) for name, c in corpora.items()
    }
    results: dict[tuple[str, str], Counts] = defaultdict(Counter)
    shared: dict[str, Counter[Key]] = defaultdict(Counter)
    with (WORK / f"{label}-test.tsv").open("w", encoding="utf-8") as out:
        for i, q in enumerate(items):
            offers_here = {}
            for donor, own in corpora.items():
                other = corpora["pg19" if donor == "tatoeba" else "tatoeba"]
                offers_here[donor] = offers(
                    own, other, prefixes[donor][i], lookup[donor]
                )
            restrictions = ["all"]
            if all(r.copy for r in offers_here.values()):
                restrictions.append("both offer")
            if not {"tom", "mary"}.intersection(q.prompt.split() + q.target.split()):
                restrictions.append("no names")
            for donor, r in offers_here.items():
                own = corpora[donor]
                other = corpora["pg19" if donor == "tatoeba" else "tatoeba"]
                print(q.uid, q.owner, q.prompt, q.target, donor, *r, sep="\t", file=out)
                prefix = prefixes[donor][i]
                stats = outcomes(r, q.target)
                stats["known"] += min(prefix) > 0
                stats.update(
                    opportunities(
                        own, other, lookup[donor].rows(prefix), q.target, shared[donor]
                    )
                )
                for group in restrictions:
                    results[(donor, group)].update(stats)
    for key, counts in results.items():
        print(label, *key, dict(counts), flush=True)
    for donor, changes in shared.items():
        print(
            label,
            donor,
            changes.total(),
            "shared gaps using",
            len(changes),
            "inputs across",
            len({(x, y) for x, y, _ in changes}),
            "opening exchanges. Most frequent",
            changes.most_common(4),
        )


def main() -> None:
    """Change which rows supply the sources and which supply the changes."""
    tests = matched(Index(OUT / "normalized"), Index(BOOKS / "normalized"))
    corpora = {"tatoeba": Corpus.read(UTTERANCES), "pg19": Corpus.read(BOOKS)}
    print("training decisions", dict(agreement(corpora["tatoeba"], corpora["pg19"])))
    for label, items in tests.items():
        compare(label, items, corpora)


if __name__ == "__main__":
    main()
