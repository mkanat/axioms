"""Show different proposals for one source to different independent readers."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.corpus.prepare import ROOT, number
from ai.training.corpus.tatoeba import words
from ai.training.rephrase.exchanges import DATA
from ai.training.rephrase.review import key
from ai.training.rephrase.variants.collect import DEST, FULL
from ai.training.rephrase.variants.variants import RULES, load

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.rephrase.exchanges import Words

FRACTIONS = RULES[1:]


class Panel(NamedTuple):
    """Keep the first reading and later repetitions separate."""

    source: str
    split: str
    folder: str
    batches: int

    def directory(self) -> Path:
        """Give each set of blind displays its own directory."""
        return DEST / self.folder

    def ratings(self) -> Path:
        """Keep only pairs of grades and display digests in the repository."""
        name = "grades" if self.folder == "review" else self.folder
        return Path(__file__).with_name(name + ".tsv")


FIRST = Panel("pg19", "test", "review", 14)
PANELS = {
    "original": FIRST,
    "dev": Panel("pg19", "dev", "dev", 7),
    "brown": Panel("brown", "train", "brown", 6),
}


class Example(NamedTuple):
    """Remember enough coordinates to check the actual passage."""

    priority: int
    book: str
    paragraph: int
    sentence: int
    at: int
    text: Words

    def source(self) -> str:
        """Read the original passage with folded case."""
        return " ".join(self.text)

    def answer(self, y: str) -> str:
        """Apply the proposed change to exactly one word."""
        return " ".join((*self.text[: self.at], y, *self.text[self.at + 1 :]))


def passages(line: str) -> Iterator[Words]:
    """Use the already tokenized paragraph, dropping an unfinished end."""
    row = line.split()
    start = 0
    for i, w in enumerate(row):
        if w in {".", "!", "?"}:
            j = i + 1
            if j < len(row) and row[j] in {'"', "'", "\u2019", "\u201d"}:
                j += 1
            yield tuple(row[start:j])
            start = j


def draw(wanted: set[str], known: set[str], panel: Panel) -> dict[str, Example]:
    """Use one occurrence per word and keep different source word sequences."""
    pool: dict[str, list[Example]] = defaultdict(list)
    with (
        (ROOT / panel.source / f"{panel.split}.txt").open(encoding="utf-8") as src,
        (ROOT / panel.source / f"{panel.split}.ids").open(encoding="utf-8") as ids,
    ):
        for n, (line, doc) in enumerate(zip(src, ids, strict=True), 1):
            for j, tokens in enumerate(
                passages(tokenize(line) if panel.source == "brown" else line)
            ):
                if not 6 <= len(tokens) <= 28:
                    continue
                text = tuple(w.casefold() for w in tokens)
                if wanted.isdisjoint(text) or words(" ".join(text)) in known:
                    continue
                for i, x in enumerate(text):
                    if x in wanted and tokens[i].islower() and text.count(x) == 1:
                        pool[x].append(
                            Example(
                                number(f"variant-pg:{n}/{j}/{i}"),
                                doc.strip(),
                                n,
                                j,
                                i,
                                text,
                            )
                        )
    picked: dict[str, Example] = {}
    seen: set[str] = set()
    for x in sorted(pool, key=lambda w: (len(pool[w]), w)):
        for example in sorted(pool[x]):
            signature = words(example.source())
            if signature not in seen:
                picked[x] = example
                seen.add(signature)
                break
    return picked


def render(panel: Panel) -> None:
    """Mix proposals while keeping any two for one source in different batches."""
    panel.directory().mkdir(exist_ok=True)
    choices, _ = load(FULL)
    if panel == FIRST:
        wanted = {x for x, row in choices.items() if len({y for y, _ in row[1:]}) > 1}
    else:
        wanted = {
            x
            for x, row in choices.items()
            if row[1][0] != row[2][0] or row[4][0] != row[5][0]
        }
    with (DATA / "train.txt").open(encoding="utf-8") as training:
        known = {words(line) for line in training}
    if panel != FIRST:
        for pair in displays(FIRST).values():
            known.update(words(part) for part in pair.split("\t"))
    picked = draw(wanted, known, panel)
    print(
        "Requested",
        len(wanted),
        "found",
        len(picked),
        "books",
        len({s.book for s in picked.values()}),
    )
    groups: list[list[str]] = []
    with (panel.directory() / "key.tsv").open("w", encoding="utf-8") as dest:
        for x, example in sorted(picked.items()):
            options = [example.answer(y) for y, _ in choices[x][1:]]
            pairs = [example.source() + "\t" + answer for answer in options]
            keys = [key(p) for p in pairs]
            print(
                x,
                example.book,
                example.paragraph,
                example.sentence,
                example.at,
                *keys,
                sep="\t",
                file=dest,
            )
            groups.append(pairs)
    distribute(panel, groups, known)


def distribute(panel: Panel, groups: Iterable[list[str]], known: set[str]) -> None:
    """Separate answers to the same prompt across balanced blind batches."""
    displayed: set[str] = set()
    batches: list[list[str]] = [[] for _ in range(panel.batches)]
    matches = 0
    for pairs in groups:
        available = set(range(panel.batches))
        for pair in sorted(set(pairs), key=key):
            digest = key(pair)
            if digest in displayed:
                raise ValueError("Duplicate or digest collision")
            displayed.add(digest)
            matches += words(pair.split("\t")[1]) in known
            k = min(available, key=lambda i: (len(batches[i]), number(f"{i}/{digest}")))
            batches[k].append(digest + "\t" + pair)
            available.remove(k)
    print("Unique pairs", len(displayed), "excluded sequences among outputs", matches)
    for k, batch in enumerate(batches):
        with (panel.directory() / f"read{k}.tsv").open("w", encoding="utf-8") as dest:
            for line in sorted(batch):
                print(line, file=dest)
    print("Batches", list(map(len, batches)))


def displays(panel: Panel) -> dict[str, str]:
    """Check for accidental display changes."""
    result: dict[str, str] = {}
    for k in range(panel.batches):
        sources: set[str] = set()
        with (panel.directory() / f"read{k}.tsv").open(encoding="utf-8") as src:
            for row in src:
                code, pair = row.rstrip().split("\t", 1)
                source, _ = pair.split("\t")
                if source in sources or code in result or code != key(pair):
                    raise ValueError(f"Invalid display {code}")
                sources.add(source)
                result[code] = pair
    return result


def grades(panel: Panel) -> dict[str, tuple[int, int]]:
    """Take exactly two judgments in the allowed range per display."""
    result: dict[str, tuple[int, int]] = {}
    with panel.ratings().open(encoding="utf-8") as src:
        for line in src:
            code, a, b = line.split()
            if code in result or int(a) not in range(4) or int(b) not in range(4):
                raise ValueError(f"Invalid marks {line}")
            result[code] = int(a), int(b)
    return result


def paired(data: dict[str, dict[str, int]], first: str, second: str) -> None:
    """Report the exact changed choices and the net direction by beginning."""
    wins = Counter[str]()
    for threshold in (1, 2, 3):
        scores = Counter[str]()
        for x, item in data.items():
            a = item[first] >= threshold
            b = item[second] >= threshold
            scores["previous"] += a
            scores["revised"] += b
            scores["gain"] += b and not a
            scores["loss"] += a and not b
            if threshold == 3:
                wins[x[:3]] += int(b) - int(a)
        print(first, second, len(data), "at least", threshold, dict(scores))
    print(
        "Beginning gains",
        sum(v > 0 for v in wins.values()),
        "losses",
        sum(v < 0 for v in wins.values()),
    )


def decisions(
    panel: Panel,
) -> tuple[dict[str, dict[str, str]], dict[str, tuple[int, int]]]:
    """Check displays and keys against paired grades before use."""
    pairs = displays(panel)
    marks = grades(panel)
    if pairs.keys() != marks.keys():
        raise ValueError("Incomplete or extra ratings")
    print("Same grade", sum(a == b for a, b in marks.values()), "of", len(marks))
    keys: dict[str, dict[str, str]] = {}
    with (panel.directory() / "key.tsv").open(encoding="utf-8") as src:
        for line in src:
            x, _, _, _, at, *codes = line.split()
            if len({pairs[code].split("\t")[0] for code in codes}) != 1:
                raise ValueError("Not paired")
            if pairs[codes[0]].split()[int(at)] != x or x in keys:
                raise ValueError("Wrong source word")
            keys[x] = dict(zip(FRACTIONS, codes, strict=True))
    if {k for row in keys.values() for k in row.values()} != pairs.keys():
        raise ValueError("Mismatch between answer key and displays")
    return keys, marks


def persist() -> None:
    """Compare all three contexts of each word with available readings."""
    panels = [decisions(panel) for panel in PANELS.values()]
    for first, second in (("coverage", "parallel"), ("apart", "both")):
        common = set.intersection(*(set(row) for row, _ in panels))
        all_changes: Counter[int] = Counter()
        by_beginning: Counter[str] = Counter()
        for x in common:
            if panels[0][0][x][first] == panels[0][0][x][second]:
                continue
            changes = sum(
                int(min(marks[keys[x][second]]) == 3)
                - int(min(marks[keys[x][first]]) == 3)
                for keys, marks in panels
            )
            all_changes[changes] += 1
            by_beginning[x[:3]] += changes
        print(
            first,
            second,
            all_changes.total(),
            "by strict difference",
            sorted(all_changes.items()),
        )
        print(
            "Net gains and losses by beginning",
            sum(n > 0 for n in by_beginning.values()),
            sum(n < 0 for n in by_beginning.values()),
        )


def report(panel: Panel) -> None:
    """Score each dissent once, even when several rules proposed that change."""
    keys, marks = decisions(panel)
    for rule in FRACTIONS:
        print(
            "All",
            rule,
            sorted(Counter(min(marks[row[rule]]) for row in keys.values()).items()),
        )
    for first, second in (
        ("coverage", "parallel"),
        ("coverage", "bounded"),
        ("parallel", "bounded"),
        ("coverage", "apart"),
        ("coverage", "both"),
        ("apart", "both"),
    ):
        data = {
            x: {name: min(marks[code]) for name, code in row.items()}
            for x, row in keys.items()
            if row[first] != row[second]
        }
        paired(data, first, second)
        if second in {"both", "parallel"}:
            print(
                "Without permitted, strict",
                sum(s[first] == 3 for x, s in data.items() if x != "permitted"),
                sum(s[second] == 3 for x, s in data.items() if x != "permitted"),
            )
        if first == "apart":
            restored = {x for x in data if keys[x]["both"] == keys[x]["coverage"]}
            print(
                "Restored",
                len(restored),
                "gains",
                sum(data[x][first] < 3 == data[x][second] for x in restored),
                "losses",
                sum(data[x][first] == 3 > data[x][second] for x in restored),
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("render", "report", "persist"))
    parser.add_argument("sample", choices=tuple(PANELS), nargs="?", default="original")
    settings = parser.parse_args()
    if settings.operation == "persist":
        persist()
    elif settings.operation == "render":
        render(PANELS[settings.sample])
    else:
        report(PANELS[settings.sample])
