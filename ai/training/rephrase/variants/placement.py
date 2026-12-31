"""Read the open placement and replacement decisions on outside prose."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from statistics import fmean
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.corpus.prepare import ROOT, number
from ai.training.corpus.tatoeba import words
from ai.training.rephrase.exchanges import DATA
from ai.training.rephrase.review import key
from ai.training.rephrase.variants.collect import FULL
from ai.training.rephrase.variants.panel import (
    PANELS,
    Panel,
    displays,
    distribute,
    grades,
    passages,
)
from ai.training.rephrase.variants.variants import load, open_edits

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.rephrase.exchanges import Words
    from ai.training.rephrase.variants.variants import Choices

PANEL = Panel("prose", "dev", "placement", 20)
SOURCES = ("brown", "books")
CASES = {
    "ordinary": (0, 1, 2, 3, 4, 5),
    "coverage_word": (0, 1),
    "coverage_position": (1, 2),
    "apart_word": (3, 4),
    "apart_position": (4, 5),
}


def answers(text: Words, rules: Choices) -> Words:
    """Hold the site fixed or allow a different position for the final choice."""
    edits = open_edits(" ".join(text), rules)
    if edits[1] == "-":
        return ("-",) * 6
    result: list[str] = []
    for a, b in ((1, 2), (4, 5)):
        at = int(edits[a].split("/")[0])
        replacement, _ = rules[text[at]][b]
        result.extend((edits[a], f"{at}/{replacement}", edits[b]))
    return tuple(result)


class Row(NamedTuple):
    """Hold source coordinates and the six decisions."""

    uid: str
    text: Words
    edits: Words

    def display(self, i: int) -> str:
        """Return the exact two texts without any information about the method."""
        if self.edits[i] == "-":
            return ""
        start, replacement = self.edits[i].split("/")
        revised = list(self.text)
        revised[int(start)] = replacement
        return " ".join(self.text) + "\t" + " ".join(revised)


def inputs(
    source: str, known: set[str], seen: set[str], rules: Choices
) -> Iterator[Row]:
    """Choose eligible texts without looking at any grade."""
    with (
        (ROOT / source / "dev.txt").open(encoding="utf-8") as src,
        (ROOT / source / "dev.ids").open(encoding="utf-8") as ids,
    ):
        for n, (line, doc) in enumerate(zip(src, ids, strict=True), 1):
            for j, tokens in enumerate(passages(tokenize(line))):
                if not 6 <= len(tokens) <= 28:
                    continue
                text = tuple(w.casefold() for w in tokens)
                signature = words(" ".join(text))
                if signature in known or signature in seen:
                    continue
                seen.add(signature)
                yield Row(f"{source}/{doc.strip()}/{n}/{j}", text, answers(text, rules))


def render() -> None:
    """Sample overall and within the disagreements for each type of decision."""
    PANEL.directory().mkdir(exist_ok=True)
    rules, _ = load(FULL)
    with (DATA / "train.txt").open(encoding="utf-8") as src:
        known = {words(line) for line in src}
    for panel in PANELS.values():
        for pair in displays(panel).values():
            known.update(words(part) for part in pair.split("\t"))
    seen: set[str] = set()
    shown: dict[str, list[str]] = defaultdict(list)
    with (PANEL.directory() / "key.tsv").open("w", encoding="utf-8") as dest:
        for source in SOURCES:
            rows = list(inputs(source, known, seen, rules))
            print(source, "offered", sum(row.edits[0] != "-" for row in rows))
            for name, slots in CASES.items():
                pool = (
                    rows
                    if name == "ordinary"
                    else [
                        row
                        for row in rows
                        if row.edits[slots[0]] != row.edits[slots[1]]
                    ]
                )
                sample = draw(pool, name)
                print(source, name, "in pool", len(pool), "sampled", len(sample))
                for row in sample:
                    pairs = [row.display(i) for i in slots]
                    codes = [key(pair) if pair else "-" for pair in pairs]
                    print(row.uid, name, *codes, sep="\t", file=dest)
                    shown[row.uid].extend(pair for pair in pairs if pair)
    print("Unique sources", len(shown))
    distribute(PANEL, shown.values(), known)


def draw(pool: list[Row], name: str) -> list[Row]:
    """Take the complete rare comparison and 96 observations elsewhere."""
    if name == "apart_word":
        return pool
    return sorted(pool, key=lambda row: number(f"place:{name}/{row.uid}"))[:96]


def change(pair: str) -> tuple[str, str]:
    """Extract the one changed word and its replacement."""
    a, b = pair.split("\t")
    changed = [(x, y) for x, y in zip(a.split(), b.split(), strict=True) if x != y]
    if len(changed) != 1:
        raise ValueError("Expected a single-word difference")
    return changed[0]


def repetitions(source: str, changes: list[tuple[str, int]]) -> None:
    """Give one vote per source spelling regardless of how often it appeared."""
    effect: dict[str, list[int]] = defaultdict(list)
    for x, delta in changes:
        effect[x].append(delta)
    print(
        source,
        "different words",
        len(effect),
        "mean change",
        fmean(fmean(xs) for xs in effect.values()),
    )
    print("Gains by word", Counter(x for x, d in changes if d > 0).most_common(5))
    print("Losses by word", Counter(x for x, d in changes if d < 0).most_common(5))


def report() -> None:
    """Keep repeated displays tied to their original paired reading."""
    items = displays(PANEL)
    ratings = grades(PANEL)
    print("Same grade", sum(a == b for a, b in ratings.values()), "of", len(ratings))
    seen: set[str] = set()
    scores: dict[tuple[str, str], list[list[int]]] = defaultdict(list)
    effects: dict[str, list[tuple[str, int]]] = defaultdict(list)
    with (PANEL.directory() / "key.tsv").open(encoding="utf-8") as src:
        for line in src:
            uid, name, *codes = line.split()
            if len(codes) != len(CASES[name]):
                raise ValueError("Missing choice")
            shown = {items[c].split("\t")[0] for c in codes if c != "-"}
            if len(shown) > 1 or (name != "ordinary" and len(set(codes)) != 2):
                raise ValueError("Invalid source comparison")
            seen.update(c for c in codes if c != "-")
            source = uid.split("/")[0]
            marks = [min(ratings[c]) if c != "-" else -1 for c in codes]
            scores[(source, name)].append(marks)
            if name == "apart_word":
                x, _ = change(items[codes[0]])
                if x != change(items[codes[1]])[0]:
                    raise ValueError("Different source words")
                effects[source].append((x, int(marks[1] == 3) - int(marks[0] == 3)))
    if seen != ratings.keys() or seen != items.keys():
        raise ValueError("Mismatched readings")
    transfers = Counter(
        tuple(pair) for source in SOURCES for pair in scores[(source, "apart_word")]
    )
    print("All grade changes at the Apart position", sorted(transfers.items()))
    for source, changes in effects.items():
        repetitions(source, changes)
    for (source, name), rows in scores.items():
        print(source, name, len(rows))
        if name == "ordinary":
            for col in zip(*rows, strict=True):
                print(sorted(Counter(col).items()))
        else:
            for threshold in (1, 2, 3):
                flags = [(a >= threshold, b >= threshold) for a, b in rows]
                print(
                    "At least",
                    threshold,
                    *[sum(col) for col in zip(*flags, strict=True)],
                    "gains",
                    flags.count((False, True)),
                    "losses",
                    flags.count((True, False)),
                )


def show(texts: list[str]) -> None:
    """Display each complete rewrite, keeping the folded tokenization visible."""
    rules, _ = load(FULL)
    labels = (
        "coverage",
        "coverage then parallel",
        "parallel",
        "apart",
        "apart then both",
        "both",
    )
    for line in texts:
        words_in = tuple(tokenize(line).casefold().split())
        row = Row("input", words_in, answers(words_in, rules))
        print("source", " ".join(words_in), sep="\t")
        for i, label in enumerate(labels):
            print(label, row.display(i).partition("\t")[2] or "(no offer)", sep="\t")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("render", "report", "try"))
    parser.add_argument("text", nargs="*")
    settings = parser.parse_args()
    if settings.operation == "render":
        render()
    elif settings.operation == "try":
        if not settings.text:
            parser.error("Provide a sentence after try.")
        show(settings.text)
    else:
        report()
