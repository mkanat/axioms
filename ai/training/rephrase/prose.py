"""Carry the frozen coverage threshold to other English writing."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.corpus.prepare import ROOT, number
from ai.training.corpus.tatoeba import words
from ai.training.rephrase.compose import Combined
from ai.training.rephrase.exchanges import OUT, TRAIN
from ai.training.rephrase.review import key
from ai.training.rephrase.run import preserved

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.rephrase.exchanges import Words
    from ai.training.rephrase.run import Choice


class Example(NamedTuple):
    """One rewording, including the original document and its source position."""

    priority: int
    origin: str
    doc: str
    n: int
    text: Words
    answer: Words
    change: str
    score: float

    def display(self) -> str:
        """Keep all input and output positions, hiding how they were selected."""
        return " ".join(self.text) + "\t" + " ".join(self.answer)

    def match(self) -> tuple[str, str, bool]:
        """Require the same document, kind of change and length band."""
        return self.doc, self.change, len(self.text) <= 12


def kind(proposal: Choice) -> str:
    """Separate addition, deletion, conserved spelling and other substitution."""
    _, x, y = proposal.edit
    if not x:
        return "insert"
    if not y:
        return "delete"
    return "spelling" if preserved(x, y) else "other"


def read(source: str) -> Iterator[tuple[int, str, str]]:
    """Retrieve test prose and keep the original document boundaries."""
    with (
        (ROOT / source / "test.txt").open(encoding="utf-8") as texts,
        (ROOT / source / "test.ids").open(encoding="utf-8") as docs,
    ):
        for n, (line, doc) in enumerate(zip(texts, docs, strict=True), 1):
            yield n, doc.strip(), tokenize(line).casefold()


def proposals(source: str, system: Combined, known: set[str]) -> list[Example]:
    """Deduplicate and remove exact training uses before choosing examples."""
    stats: Counter[str] = Counter()
    seen: set[str] = set()
    result: list[Example] = []
    for n, doc, text in read(source):
        tokens = tuple(text.split())
        stats["rows"] += 1
        if not 4 <= len(tokens) <= 24:
            continue
        stats["length"] += 1
        normalized = words(text)
        if normalized in known or normalized in seen:
            continue
        seen.add(normalized)
        stats["unique"] += 1
        c = system.answer(tokens)["dominant"]
        if c:
            stats["offered"] += 1
            result.append(
                Example(
                    number(f"prose:{source}:{n}"),
                    source,
                    doc,
                    n,
                    tokens,
                    c.edit.apply(tokens),
                    kind(c),
                    c.share,
                )
            )
            if c.share >= 0.125:
                stats["strong"] += 1
                stats[kind(c)] += 1
    print(source, dict(stats))
    return sorted(result)


def draw(population: list[Example]) -> list[tuple[str, Example]]:
    """Draw up to 64 strong examples, then try to match each to one weaker edit."""
    strong = [s for s in population if s.score >= 0.125][:64]
    low: dict[tuple[str, str, bool], list[Example]] = defaultdict(list)
    for item in population:
        if item.score < 0.125:
            low[item.match()].append(item)
    selection: list[tuple[str, Example]] = []
    for item in strong:
        selection.append(("high", item))
        choices = low[item.match()]
        if choices:
            opposite = min(choices, key=lambda c: abs(len(c.text) - len(item.text)))
            choices.remove(opposite)
            selection.append(("low", opposite))
    return selection


def render() -> None:
    """Mix both sources and both levels before independent reading."""
    system = Combined()
    with TRAIN.open(encoding="utf-8") as f:
        known = {words(line) for line in f}
    records: list[str] = []
    examples: dict[str, str] = {}
    folder = OUT / "prose"
    folder.mkdir(exist_ok=True)
    for source in ("brown", "books"):
        sample = draw(proposals(source, system, known))
        label = ""
        for level, item in sample:
            display = item.display()
            uid = key(display)
            if level == "high":
                label = uid
            if uid in examples:
                raise ValueError("Repeated display")
            examples[uid] = display
            trained = int(words(" ".join(item.answer)) in known)
            records.append(
                f"{uid}\t{source}\t{level}\t{label}\t{item.doc}\t{item.n}\t{item.score}\t{item.change}\t{trained}"
            )
    (folder / "key.tsv").write_text("\n".join(records) + "\n", encoding="utf-8")
    for n in range(4):
        entries = sorted(examples)[n::4]
        (folder / f"read{n}.tsv").write_text(
            "".join(f"{uid}\t{examples[uid]}\n" for uid in entries), encoding="utf-8"
        )
        print(n, len(entries))


def verified(folder: Path) -> dict[str, int]:
    """Match the ratings to their original displays."""
    ratings: dict[str, int] = {}
    agree = 0
    for line in (
        Path(__file__).with_name("prose.tsv").read_text(encoding="utf-8").splitlines()
    ):
        uid, a, b = line.split("\t")
        ratings[uid] = min(int(a), int(b))
        agree += a == b
    seen: set[str] = set()
    for n in range(4):
        for line in (folder / f"read{n}.tsv").read_text(encoding="utf-8").splitlines():
            uid, _, display = line.partition("\t")
            if uid != key(display):
                raise ValueError("Altered display")
            seen.add(uid)
    if ratings.keys() != seen:
        raise ValueError("Missing outputs")
    print(len(seen), "displays", agree, "agreement")
    return ratings


def report() -> None:
    """Count strict judgments on all high offers and on the matched subset."""
    folder = OUT / "prose"
    ratings = verified(folder)
    counts: dict[str, Counter[str]] = defaultdict(Counter)
    for line in (folder / "key.tsv").read_text(encoding="utf-8").splitlines():
        uid, source, level, partner, _, _, _, label, old = line.split("\t")
        for group in (source, f"{source} {label}"):
            c = counts[group]
            c[level] += 1
            c[f"{level} {ratings[uid]}"] += 1
            c["seen"] += int(old)
            if level == "low":
                c["matched high strict"] += ratings[partner] == 3
                c["gain"] += ratings[partner] == 3 and ratings[uid] != 3
                c["loss"] += ratings[partner] != 3 and ratings[uid] == 3
    for k, counts_for_kind in sorted(counts.items()):
        print(k, dict(counts_for_kind))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["render", "report"])
    if parser.parse_args().action == "render":
        render()
    else:
        report()
