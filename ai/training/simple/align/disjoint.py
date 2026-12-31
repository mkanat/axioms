"""Use two induced correspondences as the only observable links between paragraphs."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from dataclasses import asdict, dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.align import (
    compare,
    exchange,
    ledger,
    positions,
    prepare,
    score,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

MAX_DISTANCE = 3
LIMIT = 64
RULES = ("word", "unordered", "ordered", "opposite", "signed", "reflected", "joint")
TABLES = ("direct", "rotate", "twice", "supplied", "initial", "rotated_initial")
FIELDS = 5
WIDTH = 1 + len(RULES) * FIELDS
type Words = tuple[int, ...]
type Lookup = dict[int, int]


def disjoint(table: list[exchange.Link]) -> list[exchange.Link]:
    """Keep only spellings used on one side and absent from the other side."""
    excluded = {a for a, _, _ in table} & {b for _, b, _ in table}
    return [(a, b, n) for a, b, n in table if a not in excluded and b not in excluded]


def tables(original: dict[str, list[exchange.Link]]) -> dict[str, list[exchange.Link]]:
    """Change every partner only after filtering both vocabularies."""
    kept = {name: disjoint(original[name]) for name in ("direct", "twice", "supplied")}
    initial = [(a, b, n) for a, b, n in kept["direct"] if a[0] != b[0]]
    kept["rotate"] = exchange.rotate(kept["direct"])
    kept["initial"] = initial
    kept["rotated_initial"] = exchange.rotate(initial)
    return kept


def issue(
    folder: Path,
    masks: dict[str, bytes],
    options: dict[str, list[exchange.Link]],
    program: Path,
) -> None:
    """Supply separate occurrence maps and a question mask per pile."""
    ids = {w: i for i, w in enumerate(exchange.words(folder))}
    target = folder / "restricted"
    target.mkdir(exist_ok=True)
    for lang, mask in masks.items():
        (target / lang).write_bytes(mask)
    paths = []
    for label, pairs in options.items():
        path = target / label
        with path.open("w", encoding="ascii") as f:
            for x, y, _ in pairs:
                print(ids[x], ids[y], file=f)
        paths.append(path)
    exchange.issue(folder, [target, *paths], program, "disjoint")


def read(folder: Path, lang: str) -> dict[int, Words]:
    """After sealing decisions recover current openings solely for scoring."""
    mask = (folder / "restricted" / lang).read_bytes()
    data = compare.little(folder / "public" / lang)
    i = 0
    result: dict[int, Words] = {}
    for j, active in enumerate(mask):
        k = i + 1 + data[i]
        if active:
            result[j] = tuple(data[i + 1 : k])
        i = k
    if i != len(data):
        raise ValueError("Incomplete question stream")
    return result


def shown(row: Words, mode: str) -> Words:
    """Keep positions intact when deciding whether a literal word was shared."""
    return tuple(
        x % prepare.MASS if mode == "visible" or x & prepare.HIDDEN else 0 for x in row
    )


class Scan(NamedTuple):
    """One selected address, tie and coverage diagnostics."""

    rank: int
    pick: int
    ties: int
    contenders: int
    mutual: int


def records(path: Path) -> Iterator[tuple[int, list[Scan]]]:
    """Read the original winner, competitor count and unique reverse agreement."""
    data = compare.little(path)
    if len(data) % WIDTH:
        raise ValueError("Malformed selection ledger")
    for i in range(0, len(data), WIDTH):
        yield (
            data[i],
            [Scan(*data[j : j + FIELDS]) for j in range(i + 1, i + WIDTH, FIELDS)],
        )


class Code:
    """Independently recompute each gold score from participating spellings."""

    def __init__(self, links: Path, support: Path) -> None:
        """Assign one code for the two spellings and separate codes for their conjunctions."""
        self.ordinary: Lookup = {}
        self.simple: Lookup = {}
        with links.open(encoding="ascii") as f:
            for i, row in enumerate(f, 1):
                a, b = map(int, row.split())
                self.ordinary[a] = self.simple[b] = i
        if self.ordinary.keys() & self.simple.keys():
            raise ValueError("A literal match survived")
        self.n = 1 + len(self.simple)
        self.strength: Lookup = {}
        with support.open(encoding="ascii") as f:
            for raw in f:
                k, x, y = map(int, raw.split())
                if not (0 < x <= LIMIT and 0 < y <= LIMIT):
                    raise ValueError("Bad pair frequency")
                self.strength[k] = 2 * LIMIT + 1 - x - y

    def rank(self, en: Words, simple: Words) -> dict[str, int]:
        """Count all shared projected first occurrences, including zero evidence."""
        left = {self.ordinary[w] for w in en if w in self.ordinary}
        right = {self.simple[w] for w in simple if w in self.simple}
        common = sorted(left & right)
        a = {self.ordinary[w]: en.index(w) for w in en if w in self.ordinary}
        b = {self.simple[w]: simple.index(w) for w in simple if w in self.simple}
        found: dict[str, list[int]] = {name: [] for name in RULES}
        for p, x in enumerate(common):
            if x in self.strength:
                found["word"].append(self.strength[x])
            for y in common[p + 1 :]:
                delta = a[y] - a[x]
                diff = b[y] - b[x]
                value = self.strength.get(self.n * x + y)
                if value is None or max(abs(delta), abs(diff)) > MAX_DISTANCE:
                    continue
                found["unordered"].append(value)
                found["ordered" if delta * diff > 0 else "opposite"].append(value)
                if delta == diff:
                    found["signed"].append(value)
                if delta == -diff:
                    found["reflected"].append(value)
        found["joint"] = found["word"] + found["signed"]
        return {
            k: ((len(values) << 16) | (max(values) << 8) | len(common) if values else 0)
            for k, values in found.items()
        }


@dataclass(slots=True)
class Totals:
    """Recognize the article, preserving abstentions and failures before ranking."""

    n: int = 0
    admitted: int = 0
    attempted: int = 0
    candidates: int = 0
    wins: int = 0
    ties: int = 0
    split_credit: float = 0
    unique: int = 0
    unique_hit: int = 0
    mutual: int = 0
    mutual_hit: int = 0
    unavailable: int = 0
    missed: int = 0

    def add(self, x: Scan, r: int, prior: tuple[bool, bool], gold: int) -> None:
        """Keep a query in the denominator even if its entire vocabulary vanished."""
        success = x.pick == gold
        wrong = success and (not r or r != x.rank)
        absent = not success and r and r == x.rank and x.ties == 1
        if r > x.rank or wrong or absent:
            raise ValueError("Computed score differs from saved choice")
        self.n += 1
        self.admitted += r > 0
        self.attempted += x.rank > 0
        self.candidates += x.contenders
        self.wins += success
        self.ties += x.ties > 1
        if r and r == x.rank:
            self.split_credit += 1 / x.ties
        self.unique += x.ties == 1
        self.unique_hit += success and x.ties == 1
        self.mutual += x.mutual
        self.mutual_hit += success and bool(x.mutual)
        self.unavailable += success and not prior[0]
        self.missed += success and not prior[1]


type Summary = defaultdict[tuple[str, str, str, str, str, str], Totals]


class Evaluation:
    """Apply the original key after the disjoint answers have been sealed."""

    def __init__(self, folder: Path, mode: str) -> None:
        """Look up earlier direct choices and the active introductions."""
        self.folder = folder
        self.mode = mode
        self.book = ledger.Book(folder, mode)
        self.previous = compare.little(folder / "key" / f"{mode}.truth")
        self.questions = {
            lang: {i: shown(row, mode) for i, row in read(folder, lang).items()}
            for lang in prepare.LANGS
        }
        self.key = score.pairs(folder)
        self.result: Summary = defaultdict(Totals)

    def grade(self, table: str) -> None:
        """Recompute both directions of the gold vote and assess every query independently."""
        root = self.folder / "disjoint"
        prefix = f"{self.mode}.{table}."
        codes = Code(self.folder / "restricted" / table, root / (prefix + "support"))
        votes = {lang: dict(records(root / (prefix + lang))) for lang in prepare.LANGS}
        if any(
            votes[lang].keys() != self.questions[lang].keys() for lang in prepare.LANGS
        ):
            raise ValueError("Mask differs from the saved query set")
        for j, s in self.questions["simple"].items():
            i = self.key[j]
            en = self.questions["en"][i]
            original = bool(self.previous[j * len(ledger.METHODS)])
            label = self.book.names["simple"][j]
            groups = ["all"]
            if (set(s) & set(en)) <= {0}:
                groups.append("no_literal")
            ranks = codes.rank(en, s)
            for lang, q, r in (("simple", j, i), ("en", i, j)):
                prior = original, ledger.request(self.book.votes[lang], q, 0).row == r
                for rule, pick in zip(RULES, votes[lang][q], strict=True):
                    for group in groups:
                        key = self.mode, label.cohort, lang, group, table, rule
                        self.result[key].add(pick, ranks[rule], prior, r)


def grade(folder: Path) -> None:
    """Verify all saved decisions before reporting counts."""
    compare.check(folder, "disjoint")
    with (folder / "disjoint.tsv").open("w", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(
            [
                "projection",
                "cohort",
                "from",
                "group",
                "table",
                "rule",
                *asdict(Totals()),
            ]
        )
        for mode in ("visible", "hidden"):
            analysis = Evaluation(folder, mode)
            for name in TABLES:
                analysis.grade(name)
            for index, value in sorted(analysis.result.items()):
                value.split_credit = round(value.split_credit, 8)
                w.writerow([*index, *asdict(value).values()])


def run(part: str, work: Path = prepare.WORK, data: Path = prepare.DATA) -> None:
    """Create independent projection lists and evaluate the newly generated candidates."""
    folder = work / part
    options = tables(exchange.mappings(work, data))
    masks = {lang: positions.active(data, part, lang) for lang in prepare.LANGS}
    issue(folder, masks, options, prepare.compile_program("disjoint", work))
    grade(folder)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=prepare.PARTS[1:])
    run(parser.parse_args().part)
