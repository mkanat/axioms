"""Choose novel and matched requests using only incidence and held-out Masses."""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import pairwise, product
from typing import TYPE_CHECKING, NamedTuple

from ai.training.construction.run import HERE, OUT
from ai.training.corpus.prepare import ROOT, number

if TYPE_CHECKING:
    from collections.abc import Iterator

WORK = OUT / "pairs"
type Pair = tuple[str, str]


class Example(NamedTuple):
    """Adjacent words and a reference sentence external to construction."""

    corpus: str
    index: int
    first: str
    second: str

    @property
    def request(self) -> str:
        """Only these two lexically ordered Masses go to the constructor."""
        return " ".join(sorted((self.first, self.second)))


def corpus_rows(split: str) -> Iterator[tuple[str, int, str, str]]:
    """Read the same pooled Brown and Books rows for all surveys."""
    for corpus in ("brown", "books"):
        body = (ROOT / corpus / f"{split}.txt").read_text().splitlines()
        ids = (ROOT / corpus / f"{split}.ids").read_text().splitlines()
        for i, (doc, line) in enumerate(zip(ids, body, strict=True)):
            yield corpus, i, doc, line


class Inventory:
    """Record exact and more permissive readings of each training row."""

    def __init__(self):
        """Treat every lowercase letter run as another possible word for screening."""
        self.count: Counter[str] = Counter()
        self.docs: dict[str, set[str]] = defaultdict(set)
        self.rows: dict[str, set[int]] = defaultdict(set)
        self.runs: dict[str, set[int]] = defaultdict(set)
        self.next_to: set[Pair] = set()
        for i, (_, _, doc, line) in enumerate(corpus_rows("train")):
            tokens = line.casefold().split()
            self.count.update(tokens)
            for token in set(tokens):
                self.docs[token].add(doc)
                self.rows[token].add(i)
            words = re.findall(r"[a-z]+", line.casefold())
            for token in set(words):
                self.runs[token].add(i)
            for seq in (tokens, words):
                self.next_to.update(pairwise(seq))

    def familiar(self) -> set[str]:
        """Select words with enough occurrences and distinct documents."""
        return {
            w
            for w, n in self.count.items()
            if 50 <= n <= 1200
            and len(w) >= 4
            and w.isalpha()
            and len(self.docs[w]) >= 10
        }

    def references(self) -> Iterator[tuple[Example, bool]]:
        """Select unfamiliar adjacencies, distinguishing unfamiliar pairs."""
        exclude = {
            tuple(sorted(line.split()))
            for name in ("requests.txt", "requests2.txt")
            for line in (HERE / name).read_text().splitlines()
        }
        eligible = self.familiar()
        for corpus, i, _, line in corpus_rows("test"):
            row = line.split()
            if not 7 <= len(row) <= 30 or row[-1] not in {".", "?", "!"}:
                continue
            frequencies = Counter(line.casefold().split())
            for a, b in pairwise(row):
                if (
                    a not in eligible
                    or b not in eligible
                    or frequencies[a] != 1
                    or frequencies[b] != 1
                ):
                    continue
                if (
                    (a, b) in self.next_to
                    or (b, a) in self.next_to
                    or tuple(sorted((a, b))) in exclude
                ):
                    continue
                seen = bool(self.rows[a] & self.rows[b])
                if seen or self.runs[a].isdisjoint(self.runs[b]):
                    yield Example(corpus, i, a, b), seen

    def options(self) -> Iterator[tuple[Fraction, int, Example, Example]]:
        """Match the same word in the same slot. Bound the partner count ratio."""
        buckets: dict[tuple[str, int, str, bool], list[Example]] = defaultdict(list)
        for example, seen in self.references():
            for position, word in enumerate(example[2:]):
                buckets[(example.corpus, position, word, seen)].append(example)
        for (corpus, position, word, seen), pool in list(buckets.items()):
            if seen:
                continue
            others = buckets.get((corpus, position, word, True), [])
            for novel, known in product(pool, others):
                if novel.index == known.index:
                    continue
                a = self.count[novel.first if position else novel.second]
                b = self.count[known.first if position else known.second]
                ratio = Fraction(max(a, b), min(a, b))
                if ratio <= Fraction(6, 5):
                    yield ratio, number(f"{novel} {known}"), novel, known

    def select(self) -> list[tuple[Example, Example]]:
        """Reserve 64 disjoint comparisons before looking at any generated output."""
        used: set[str] = set()
        rows: set[tuple[str, int]] = set()
        output: list[tuple[Example, Example]] = []
        for _, _, novel, known in sorted(self.options()):
            words = {*novel[2:], *known[2:]}
            sources = {novel[:2], known[:2]}
            if used & words or rows & sources:
                continue
            used.update(words)
            rows.update(sources)
            output.append((novel, known))
            if len(output) == 64:
                return output
        raise ValueError(f"Found only {len(output)} disjoint comparisons")


def create() -> None:
    """Write the reference key separately from the unordered input file."""
    inventory = Inventory()
    panel = inventory.select()
    requests = sorted(example.request for block in panel for example in block)
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / "requests.txt").write_text("".join(f"{q}\n" for q in requests))
    with (WORK / "panel.tsv").open("w") as stream:
        for i, block in enumerate(panel, 1):
            for kind, example in zip(("new", "known"), block, strict=True):
                a, b = example.first, example.second
                print(
                    i,
                    kind,
                    *example,
                    inventory.count[a],
                    inventory.count[b],
                    len(inventory.rows[a] & inventory.rows[b]),
                    sep="\t",
                    file=stream,
                )
    cases = {e.request: e for block in panel for e in block}
    sources = {(corpus, i): line for corpus, i, _, line in corpus_rows("test")}
    with (WORK / "witnesses.tsv").open("w") as stream:
        for i, request in enumerate(sorted(cases, key=number), 1):
            example = cases[request]
            print(i, request, sources[example[:2]], sep="\t", file=stream)
    for name in ("requests.txt", "requests2.txt"):
        pairs = [
            line.split()
            for line in (HERE / name).read_text().splitlines()
            if " " in line
        ]
        new = [
            (a, b) for a, b in pairs if inventory.rows[a].isdisjoint(inventory.rows[b])
        ]
        print(name, "absent of", len(pairs), new)
    print("Matched comparisons", len(panel))


if __name__ == "__main__":
    create()
