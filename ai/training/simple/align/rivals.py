"""Compare two candidate openings when the titles alone designate the wrong item."""

from __future__ import annotations

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.align.prepare import (
    DATA,
    DIGIT,
    HIDDEN,
    LANGS,
    MASS,
    MAX,
    PARTS,
    UPPER,
    WORK,
    lines,
    row,
)
from ai.training.simple.align.score import groups, shared, sixes

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path

type Words = tuple[str, ...]
type Tape = tuple[int, ...]
type Direction = dict[str, int]
type Origin = tuple[int, int, int]
type Pair = tuple[int, int]
type Rank = tuple[int, ...]
BREAK = 0
FOUR = 4
LIMIT = 64
PATTERNS = (
    "may refer to",
    "may also refer to",
    "can refer to",
    "can also refer to",
    "may mean",
    "can mean",
    "may stand for",
    "can stand for",
)


def read(path: Path) -> Iterator[bytes]:
    """Open exact LF records with all spaces and punctuation intact."""
    with path.open("rb") as f:
        for line in f:
            yield line.removesuffix(b"\n")


class Public(NamedTuple):
    """A question followed by its two possible answers."""

    question: bytes
    a: bytes
    b: bytes


class Key(NamedTuple):
    """These fields enter grading only."""

    lang: str
    index: int
    first: bool


def raw(folder: Path, part: str, lang: str) -> Iterator[tuple[Key, Public]]:
    """Use a checksum to choose one of two permissible candidate orders."""
    target = "simple" if lang == "en" else "en"
    files = (f"{part}.{s}.txt" for s in (lang, target, "rival." + target))
    items = [read(folder / name) for name in files]
    for i, (source, answer, rival) in enumerate(zip(*items, strict=True)):
        if not rival:
            continue
        key = f"simple rival/{part}/{lang}/{i}".encode("ascii")
        first = bool(hashlib.sha256(key).digest()[0] & 1)
        a, b = (answer, rival) if first else (rival, answer)
        yield Key(lang, i, first), Public(source, a, b)


def packed(text: bytes, vocabulary: dict[str, int]) -> Tape:
    """Keep 96 original positions with the same flags as in the direct experiment."""
    return tuple(row(text, vocabulary)[1:])


def project(words: Tape, *, hidden: bool) -> Tape:
    """Mask independently in each paragraph, keeping the original coordinates."""
    return tuple(w if not hidden or w & HIDDEN else 0 for w in words)


def keys(words: Tape) -> set[int]:
    """Singletons and positive adjacent pairs use disjoint ranges of integers."""
    raw = [w % MASS for w in words]
    result = {w for w in raw if w}
    result.update(a * MASS + b for a, b in pairwise(raw) if a and b)
    return result


type Frequencies = tuple[Counter[int], Counter[int]]


def background(folder: Path, part: str, lang: str) -> Iterator[bytes]:
    """Use only paired pools and the eligible rival openings of this edition."""
    for _, text in lines(folder, part, lang):
        yield text
    for p in ("train",) if part == "train" else ("train", part):
        yield from read(folder / "different" / f"{p}.rival.{lang}.txt")


def counts(
    rows: Iterator[bytes], vocabulary: dict[str, int], wanted: tuple[set[int], set[int]]
) -> Frequencies:
    """Count qualifying and nonqualifying rows once per Mass within each projection."""
    seen: set[bytes] = set()
    visible: Counter[int] = Counter()
    hidden: Counter[int] = Counter()
    for text in rows:
        if not text:
            continue
        digest = hashlib.sha256(text).digest()
        if digest in seen:
            continue
        seen.add(digest)
        original = text.decode("utf-8").split(" ", MAX)[:MAX]
        words = [vocabulary.get(w.casefold(), 0) for w in original]
        omitted = set(words[:FOUR])
        full: set[int] = set()
        lower: set[int] = set()
        previous = last = 0
        for word, spelling in zip(words, original, strict=True):
            current = 0
            if word:
                if word in wanted[0]:
                    full.add(word)
                if previous and (k := previous * MASS + word) in wanted[0]:
                    full.add(k)
                if word not in omitted and spelling.islower() and spelling.isalpha():
                    current = word
                    if word in wanted[1]:
                        lower.add(word)
                    if last and (k := last * MASS + word) in wanted[1]:
                        lower.add(k)
            previous, last = word, current
        visible.update(full)
        hidden.update(lower)
    return visible, hidden


class Mass:
    """Spelling, first position, bounded position triples and simpler controls."""

    def __init__(self, words: Tape) -> None:
        """Count first uses and bounded positions among the surviving words."""
        self.flags = words
        self.raw = [w % MASS for w in words]
        self.first: dict[int, int] = {}
        self.at: dict[int, list[int]] = defaultdict(list)
        self.origins = keys(words)
        self.triples: set[Origin] = set()
        self.near: set[Pair] = set()
        self.endpoints: set[Pair] = set()
        for i, w in enumerate(self.raw):
            if not w:
                continue
            self.first.setdefault(w, i)
            self.at[w].append(i)
            for k in range(i + 1, min(i + FOUR + 1, len(words))):
                if other := self.raw[k]:
                    self.triples.add((w, k - i, other))
                    self.near.add((w, other))
                    self.endpoints.add((min(w, other), max(w, other)))


def longest(a: Mass, b: Mass) -> int:
    """Find a contiguous passage with no intervening excluded position."""
    best = 0
    before: dict[int, int] = {}
    for w in a.raw:
        if w and w in b.at:
            before = {k: 1 + before.get(k - 1, 0) for k in b.at[w]}
            best = max(best, *before.values())
        else:
            before = {}
    return best


def compare(a: Mass, b: Mass, f: Frequencies) -> dict[str, Rank]:
    """Each quantity is computed from positions, with no page labels."""
    common = a.first.keys() & b.first.keys()
    origins = a.origins & b.origins
    evidence = [
        f[0][w] + f[1][w]
        for w in origins
        if 0 < f[0][w] <= LIMIT and 0 < f[1][w] <= LIMIT
    ]
    direct = Counter(a.first[w] - b.first[w] for w in common)
    reverse = Counter(a.first[w] + b.first[w] for w in common)
    forward = max(direct.values(), default=0)
    reflected = max(reverse.values(), default=0)
    prefix = 0
    for x, y in zip(a.raw, b.raw, strict=False):
        if not x or x != y:
            break
        prefix += 1
    digits = sum(bool(a.flags[a.first[w]] & DIGIT) for w in common)
    caps = sum(bool(a.flags[a.first[w]] & b.flags[b.first[w]] & UPPER) for w in common)
    opening = (set(a.raw[:FOUR]) & set(b.raw[:FOUR])) - {BREAK}
    return {
        "places": (len(evidence), -min(evidence, default=129), forward, len(common)),
        "origin_count": (len(evidence),),
        "bag": (len(common),),
        "uppercase": (caps,),
        "digits": (digits,),
        "start": (prefix,),
        "first": (int(prefix > 0),),
        "opening": (len(opening),),
        "longest": (longest(a, b),),
        "shift": (forward,),
        "reflected": (reflected,),
        "adjacent": (sum(w >= MASS for w in origins),),
        "near": (len(a.triples & b.triples),),
        "near_reflected": (sum((y, d, x) in b.triples for x, d, y in a.triples),),
        "near_order": (len(a.near & b.near),),
        "near_bag": (len(a.endpoints & b.endpoints),),
    }


type Encoded = tuple[Tape, Tape, Tape]


def judge(sample: Encoded, f: Frequencies, *, hidden: bool) -> Direction:
    """Compare left candidate to right candidate with all exact ties intact."""
    q, a, b = (Mass(project(w, hidden=hidden)) for w in sample)
    left, right = compare(q, a, f), compare(q, b, f)
    return {
        name: (score > right[name]) - (score < right[name])
        for name, score in left.items()
    }


def write(cases: Sequence[Public], data: Path, part: str, out: Path) -> None:
    """Publish ballots before consulting any of the scoring fields."""
    vocabulary: dict[str, int] = {}
    rows: list[Encoded] = []
    needed: tuple[set[int], set[int]] = set(), set()
    for source, a, b in cases:
        q = packed(source, vocabulary)
        needed[0].update(keys(q))
        needed[1].update(keys(project(q, hidden=True)))
        rows.append((q, packed(a, vocabulary), packed(b, vocabulary)))
    en = counts(background(data, part, "en"), vocabulary, needed)
    simple = counts(background(data, part, "simple"), vocabulary, needed)
    with out.open("w", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        for i, triple in enumerate(rows):
            visible = judge(triple, (en[0], simple[0]), hidden=False)
            hidden = judge(triple, (en[1], simple[1]), hidden=True)
            if i == 0:
                w.writerow(["index", "projection", *visible])
            w.writerow([i, "visible", *visible.values()])
            w.writerow([i, "hidden", *hidden.values()])


def words(text: bytes) -> Words:
    """Full visible positions for evaluating overlaps after the vote."""
    return tuple(text.decode("utf-8").split(" ", MAX)[:MAX]) if text else ()


def list_like(sample: Public) -> bool:
    """Flag a broad family of explicit indicators of multiple senses."""
    return any(
        any(
            f" {phrase} " in f" {text.decode('utf-8').casefold()} "
            for phrase in PATTERNS
        )
        for text in sample
    )


def folded(text: Words) -> Words:
    """Use all positions including punctuation for the long-overlap diagnostics."""
    return tuple(w.casefold() for w in text)


class Metadata:
    """Evaluation-only checks on disambiguation flags and overlap."""

    def __init__(self, folder: Path, part: str) -> None:
        """Load the precomputed flags without supplying them to the ranker."""
        self.marks = {
            p: list(map(int, read(folder / f"{p}.marks")))
            for p in dict.fromkeys(("train", part))
        }
        self.main = self.marks[part]
        self.prior = [
            any(x != b"-" for x in line.split(b"\t")[:2])
            for line in read(folder / f"{part}.overlap")
        ]
        self.other = list(read(folder / f"{part}.rival.simple.meta"))

    def marked(self, key: Key) -> bool:
        """Inspect Simple metadata for either role in which that edition appears."""
        if self.main[key.index]:
            return True
        if key.lang == "en":
            _, _, p, i, paired = self.other[key.index].split(b"\t")
            if paired != b"1":
                raise ValueError("No mark available for Simple rival")
            return bool(self.marks[p.decode("ascii")][int(i)])
        return False


def panels(key: Key, sample: Public, visible: Direction, meta: Metadata) -> list[str]:
    """Decide membership after the visible and hidden votes have both been recorded."""
    q, a, b = map(words, sample)
    true, rival = (a, b) if key.first else (b, a)
    result = ["all"]
    diag = groups(q, true, known=meta.prior[key.index])
    result.extend("original_" + s for s in diag if s != "all")
    listed = list_like(sample) or meta.marked(key)
    result.append("lists" if listed else "no_lists")
    if sixes(folded(true)) & sixes(folded(rival)):
        result.append("rivals_six")
    else:
        result.append("rivals_no_six")
    if not shared(q[:FOUR], true[:FOUR]):
        result.append("no_opening")
    if visible["first"] < 0:
        result.append("wrong_first")
    if visible["opening"] < 0:
        result.append("wrong_opening")
    if visible["first"] < 0 or visible["opening"] < 0:
        result.append("wrong_start")
        if "no_six" in diag:
            result.append("wrong_no_six")
            if not listed:
                result.append("wrong_no_six_or_lists")
                if "rivals_no_six" in result and not meta.prior[key.index]:
                    result.append("wrong_separate")
    return result


@dataclass(slots=True)
class Totals:
    """Count ties as half in score and keep all raw directions."""

    n: int = 0
    wins: int = 0
    losses: int = 0
    ties: int = 0
    credit: float = 0
    favor_places: float = 0
    favor_rule: float = 0

    def add(self, choice: int, places: int) -> None:
        """Keep the paired comparison defined even in a tie."""
        self.n += 1
        self.wins += choice > 0
        self.losses += choice < 0
        self.ties += choice == 0
        self.credit += (choice + 1) / 2
        self.favor_places += max(places - choice, 0) / 2
        self.favor_rule += max(choice - places, 0) / 2


def grade(
    samples: list[tuple[Key, Public]], data: Path, part: str, folder: Path
) -> None:
    """Unblind the saved choices only after all rival ballots are on disk."""
    counts_: defaultdict[tuple[str, str, str, str], Totals] = defaultdict(Totals)
    metadata = Metadata(data / "different", part)
    with (
        (folder / "ballots.tsv").open(encoding="utf-8") as source,
        (folder / "judged.tsv").open("w", encoding="utf-8") as out,
    ):
        table = csv.DictReader(source, delimiter="\t")
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(
            ["from", "row", "projection", "groups", *(table.fieldnames or [])[2:]]
        )
        for i, (key, sample) in enumerate(samples):
            groups_: list[str] = []
            for mode in ("visible", "hidden"):
                row_ = next(table)
                if int(row_.pop("index")) != i or row_.pop("projection") != mode:
                    raise ValueError("Ballot order mismatch")
                sign = 1 if key.first else -1
                values = {rule: sign * int(x) for rule, x in row_.items()}
                if mode == "visible":
                    groups_ = panels(key, sample, values, metadata)
                writer.writerow(
                    [key.lang, key.index, mode, ",".join(groups_), *values.values()]
                )
                for name in groups_:
                    for rule, answer in values.items():
                        counts_[(key.lang, mode, name, rule)].add(
                            answer, values["places"]
                        )
        if next(table, None) is not None:
            raise ValueError("Unexpected ballots")
    with (folder / "report.tsv").open("w", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["from", "projection", "group", "rule", *asdict(Totals())])
        for key, t in sorted(counts_.items()):
            if (
                t.n != t.wins + t.ties + t.losses
                or t.credit + t.favor_places - t.favor_rule
                != counts_[(*key[:3], "places")].credit
            ):
                raise ValueError("Inconsistent paired totals")
            w.writerow([*key, *asdict(t).values()])


def run(part: str, data: Path = DATA, work: Path = WORK) -> None:
    """Separate unlabelled recognition from grading with the item labels."""
    folder = work / part / "rivals"
    folder.mkdir(parents=True, exist_ok=True)
    samples = [case for lang in LANGS for case in raw(data / "different", part, lang)]
    out = folder / "ballots.tsv"
    write([s for _, s in samples], data, part, out)
    with out.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    (folder / "ballots.sha256").write_text(f"{digest}  {out}\n", encoding="utf-8")
    grade(samples, data, part, folder)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=PARTS)
    run(parser.parse_args().part)
