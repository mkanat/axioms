"""Compare the external positions of one Mass with those of two-word Collections."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import pairwise
from typing import TYPE_CHECKING

from ai.training.substitution import matching
from ai.training.substitution.audit import credit, read_ratings
from ai.training.substitution.run import (
    BASE,
    OUTPUT,
    Request,
    blind,
    key,
    overlap,
    paragraphs,
)

if TYPE_CHECKING:
    from collections.abc import Iterator


def collections(counts: Counter[str]) -> dict[tuple[str, str], str]:
    """Count lowercase alphabetic pairs at all adjacent positions in a paragraph."""
    # A frequent pair cannot have an infrequent member.
    words = [w for w, n in counts.items() if n >= 200 and w.isalpha() and w.islower()]
    ids = {word: i for i, word in enumerate(words)}
    width = len(words)
    totals: Counter[int] = Counter()
    for row in paragraphs():
        adjacent = pairwise(ids.get(word) for word in row)
        totals.update(
            a * width + b for a, b in adjacent if a is not None and b is not None
        )
    result = {}
    for code, n in totals.items():
        if n >= 200:
            a, b = divmod(code, width)
            result[(words[a], words[b])] = f"{words[a]} {words[b]}"
    return result


def other_rows(split: str) -> Iterator[list[str]]:
    """Yield both non-Wiki corpora in a fixed order."""
    for name in ("brown", "books"):
        with (BASE / name / f"{split}.txt").open(encoding="utf-8") as stream:
            for line in stream:
                yield line.split()


@dataclass
class Evidence:
    """Keep Wiki positions apart from the positions in Brown and Books."""

    ids: dict[str, int]
    wiki: dict[str, set[int]]
    other: dict[str, set[int]]

    def frame(self, left: str, right: str) -> int:
        """Encode two origins in order. Zero denotes an unknown Mass."""
        return self.ids.get(left, 0) * (len(self.ids) + 1) + self.ids.get(right, 0)

    def record(
        self,
        rows: Iterator[list[str]],
        dest: dict[str, set[int]],
        pairs: dict[tuple[str, str], str],
    ) -> None:
        """Align on the immediate exterior Masses of words and pairs."""
        for row in rows:
            for i in range(1, len(row) - 1):
                if row[i] in self.wiki:
                    dest[row[i]].add(self.frame(row[i - 1], row[i + 1]))
                if i + 2 < len(row) and (phrase := pairs.get((row[i], row[i + 1]))):
                    dest[phrase].add(self.frame(row[i - 1], row[i + 2]))


def learn() -> Evidence:
    """Prepare an index of two-origin positions."""
    counts: Counter[str] = Counter()
    for row in paragraphs():
        counts.update(row)
    pairs = collections(counts)
    ids = {word: i for i, word in enumerate(counts, 1)}
    singles = {
        w
        for w, n in counts.items()
        if n >= 200 and w.isalpha() and w.islower() and len(w) >= 4
    }
    print(len(singles), "words", len(pairs), "two-word Collections", flush=True)
    index = Evidence(
        ids, {w: set() for w in sorted(singles | set(pairs.values()))}, defaultdict(set)
    )
    index.record(paragraphs(), index.wiki, pairs)
    index.record(other_rows("train"), index.other, pairs)
    return index


@dataclass(frozen=True)
class Pair:
    """A proposed replacement plus the alternative with the greatest raw support."""

    word: str
    phrase: str
    control: str
    support: int
    tied: bool
    lead: float
    score: float

    def reciprocal(self, index: Evidence) -> bool:
        """Check that the Collection uniquely selects this single Mass in Wiki."""
        excluded = {self.word, *self.phrase.split()}
        for word, frames in index.wiki.items():
            if (
                " " not in word
                and word not in excluded
                and overlap(index.wiki[self.phrase], frames) >= self.score
            ):
                return False
        return True


def propose(index: Evidence) -> Iterator[Pair]:
    """Require at least two distinct aligned positions in the independent corpora."""
    offers = {
        f: [] for word, frames in index.other.items() if " " not in word for f in frames
    }
    for phrase, frames in index.wiki.items():
        if " " in phrase:
            for f in frames:
                if f in offers:
                    offers[f].append(phrase)
    for word, frames in index.other.items():
        if " " in word or len(frames) < 2:
            continue
        counts = Counter(y for f in frames for y in offers[f])
        choices = [y for y, n in counts.items() if n >= 2 and word not in y.split()]
        if len(choices) < 2:
            continue
        scores = {y: overlap(index.wiki[word], index.wiki[y]) for y in choices}
        common = min(choices, key=lambda y: (-counts[y], -scores[y], y))
        tied = sum(counts[y] == counts[common] for y in choices) > 1
        best, next_best = sorted(choices, key=scores.__getitem__, reverse=True)[:2]
        lead = scores[best] - scores[next_best]
        if lead > 0:
            yield Pair(word, best, common, counts[best], tied, lead, scores[best])


def write_proposals(index: Evidence, pairs: list[Pair]) -> None:
    """Show two independent anchor pairs for every proposed substitution."""
    origins = ["", *index.ids]
    lines = [
        "word\tchoice\tcontrol\tsupport\toverlap\tlead\tpositions 1\tpositions 2\n"
    ]
    for p in pairs:
        shared = index.other[p.word] & index.wiki[p.phrase]
        witnesses = []
        for code in sorted(shared)[:2]:
            left, right = divmod(code, len(origins))
            witnesses.append(f"{origins[left]} _ {origins[right]}")
        lines.append(
            f"{p.word}\t{p.phrase}\t{p.control}\t{p.support}\t{p.score:.6f}\t{p.lead:.6f}\t{witnesses[0]}\t{witnesses[1]}\n"
        )
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / "proposals.tsv").write_text("".join(lines), encoding="utf-8")


def fresh(index: Evidence, pairs: list[Pair], split: str) -> dict[str, list[Request]]:
    """Keep new positions for the source and both possible rewrites."""
    choice = {p.word: p for p in pairs}
    examples: dict[str, list[Request]] = defaultdict(list)
    for row in other_rows(split):
        if not 19 <= len(row) <= 30:
            continue
        for i in range(1, len(row) - 1):
            pair = choice.get(row[i])
            if not pair or row[i - 1] not in index.ids or row[i + 1] not in index.ids:
                continue
            position = index.frame(row[i - 1], row[i + 1])
            if all(
                position not in index.wiki[w]
                and position not in index.other.get(w, set())
                for w in (pair.word, pair.control, pair.phrase)
            ):
                examples[pair.word].append(Request(tuple(row), i))
    return examples


def choose(index: Evidence, split: str) -> tuple[matching.Panel, matching.Panel]:
    """Try the best-separated alignments on a separate set of sentences."""
    pairs = sorted(propose(index), key=lambda p: (-p.lead, p.word))
    write_proposals(index, pairs)
    examples = fresh(index, pairs, split)
    print(
        len(pairs),
        "preferred Collections",
        len(examples),
        "with new positions",
        flush=True,
    )
    selected: dict[str, list[tuple[Pair, Request]]] = {"reciprocal": [], "one-way": []}
    used: set[tuple[str, ...]] = set()
    for p in pairs:
        available = [q for q in examples.get(p.word, []) if q.words not in used]
        if not available:
            continue
        group = "reciprocal" if p.reciprocal(index) else "one-way"
        if len(selected[group]) >= 24:
            continue
        query = min(available, key=lambda q: sha256(q.marked().encode()).digest())
        selected[group].append((p, query))
        used.add(query.words)
        if all(len(items) == 24 for items in selected.values()):
            break
    with (BASE / "brown" / f"{split}.txt").open(encoding="utf-8") as stream:
        brown = {tuple(row.split()) for row in stream}
    return selected, matching.match(index, pairs, examples, selected, brown)


def generate() -> tuple[matching.Panel, matching.Panel]:
    """Make a blind panel without consulting the judgments."""
    index = learn()
    selected, matched = choose(index, "test")
    report = ["group\tmarked\tcontrol\tchoice\tsupport\tlead\toverlap\n"]
    rows: set[tuple[Request, str]] = set()
    for group, items in selected.items():
        for p, q in items:
            rows.update(((q, p.phrase), (q, p.control)))
            report.append(
                f"{group}\t{q.marked()}\t{p.control}\t{p.phrase}\t{p.support}\t{p.lead:.6f}\t{p.score:.6f}\n"
            )
    blind(rows, "expand_blind.tsv")
    (OUTPUT / "expand.tsv").write_text("".join(report), encoding="utf-8")
    matching.write(matched)
    return selected, matched


def main() -> None:
    """Repeat the held-out expansion audit from training text and ratings."""
    selected, matched = generate()
    ids = {
        key(q, y)
        for items in selected.values()
        for p, q in items
        for y in (p.phrase, p.control)
    }
    ratings = read_ratings("expand_ratings.tsv", ids)
    for group, items in selected.items():
        print(group, len(items), "control ties", sum(p.tied for p, q in items))
        for method in ("control", "phrase"):
            votes = [
                ratings[key(q, p.control if method == "control" else p.phrase)]
                for p, q in items
            ]
            untied = [v for v, (p, _) in zip(votes, items, strict=True) if not p.tied]
            print(
                method,
                "grammar, coherence, gist",
                *credit(votes),
                "when control unique",
                *credit(untied),
            )
    matching.score(matched)


if __name__ == "__main__":
    main()
