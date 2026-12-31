"""Infer signed directional comparisons from examples, then try pairing."""

from __future__ import annotations

import argparse
import math
import struct
import subprocess
from array import array
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

SOURCE = Path(__file__).resolve().parents[2] / "scale_meaning/age.txt"
ROOT = Path("tmp/symbols")
WORK = ROOT / "allpairs/analogy"
type Frame = tuple[int, int]
type Pair = tuple[int, int]
type Masks = dict[Frame, tuple[int, int]]
type Leaders = list[list[Frame]]
type Transfer = list[list[tuple[str, str]]]
FOLDS = 8
ALL = (1 << 32) - 1


def sign(n: int | Fraction) -> int:
    """Return a three-way comparison."""
    return (n > 0) - (n < 0)


def summary(values: Sequence[int]) -> str:
    """Count wins/losses/ties."""
    return "/".join(str(values.count(k)) for k in [1, -1, 0])


def compare(first: Sequence[int], second: Sequence[int]) -> str:
    """Strict wins gained/lost by second method."""
    return summary(
        [int(y > 0) - int(x > 0) for x, y in zip(first, second, strict=True)]
    )


@dataclass
class Row:
    """All positions observed for a center."""

    uses: int = 0
    single: Counter[Frame] = field(default_factory=Counter)
    joint: Counter[Frame] = field(default_factory=Counter)
    near: Counter[int] = field(default_factory=Counter)

    def add(self, left: int, right: int) -> None:
        """Use zero only as a boundary marker or unused slot."""
        self.uses += 1
        if left:
            self.single[(left, 0)] += 1
        if right:
            self.single[(0, right)] += 1
        if left and right:
            self.joint[(left, right)] += 1


def records(path: Path, width: int) -> Iterator[tuple[int, ...]]:
    """Read native uint32 records in batches."""
    with path.open("rb") as handle:
        while data := handle.read(4 * width * 16384):
            yield from struct.iter_unpack(f"={width}I", data)


def scan(index: Path, size: int, targets: set[int], out: Path, mode: str) -> None:
    """Scan the corpus once per request."""
    with out.open("wb") as handle:
        subprocess.run(
            [WORK / "scan", str(size), mode, index / "text"],
            input=" ".join(map(str, sorted(targets))).encode(),
            stdout=handle,
            check=True,
        )


def gather(path: Path, bases: set[int]) -> tuple[dict[int, Row], dict[int, Row]]:
    """Separate co-mentions among the question words from isolated uses."""
    pooled: dict[int, Row] = defaultdict(Row)
    isolated: dict[int, Row] = defaultdict(Row)
    for rec in records(path, 18):
        word = rec[9]
        row = pooled[word]
        row.add(rec[8], rec[10])
        if rec[0]:
            isolated[word].add(rec[8], rec[10])
        if word in bases:
            row.near.update(rec[1:9])
            row.near.update(rec[10:])
    for word in bases:
        pooled[word].near.pop(0, None)
        pooled[word].near.pop(word, None)
    return pooled, isolated


def fold(i: int) -> int:
    """Group the two pairs and both spellings on the same lines."""
    return i // 2 % FOLDS


def omit(k: int) -> int:
    """Four omitted cases per fold."""
    return 0x30003 << (2 * k)


def decisions(rows: dict[int, Row], pairs: list[Pair], *, joint: bool = False) -> Masks:
    """Compress each origin's answers as positive and negative bit sets."""
    masks: Masks = {}
    for i, (a, b) in enumerate(pairs):
        x, y = rows[a], rows[b]
        left, right = (x.joint, y.joint) if joint else (x.single, y.single)
        for f in left.keys() | right.keys():
            p, q = masks.get(f, (0, 0))
            d = right[f] * x.uses - left[f] * y.uses
            masks[f] = (p | ((d > 0) << i), q | ((d < 0) << i))
    return masks


def winners(
    masks: Masks, keep: int, *, reverse: bool = False
) -> tuple[int, list[Frame]]:
    """Keep all tied leaders with at least one strict vote."""
    wins = 0
    best: list[Frame] = []
    for f, answers in masks.items():
        count = (answers[int(reverse)] & keep).bit_count()
        if count > wins:
            best = []
            wins = count
        if count and count == wins:
            best.append(f)
    return wins, sorted(best)


def induce(masks: Masks, words: list[str], *, reverse: bool = False) -> Leaders:
    """Show training margin in counts of strict choices and all leading origins."""
    leaders: Leaders = []
    for k in range(FOLDS):
        n, top = winners(masks, ALL ^ omit(k), reverse=reverse)
        print(k, n, len(top), [(words[a], words[b]) for a, b in top[:8]])
        leaders.append(top)
    return leaders


def control(masks: Masks) -> None:
    """Enumerate every line-wise interchange of first and second roles."""
    patterns = set(masks.values())
    hist: Counter[int] = Counter()
    for bits in range(1 << FOLDS):
        flip = sum(omit(k) for k in range(FOLDS) if bits >> k & 1)
        best = max(((p & ~flip) | (q & flip)).bit_count() for p, q in patterns)
        hist[best] += 1
    one = [sum(bool(p >> i & 1) for p, q in masks.values()) for i in range(32)]
    print("one example", one[0], min(one), max(one), "max wins", sorted(hist.items()))
    print(
        "first one, two, three demonstrations",
        [len(winners(masks, (1 << k) - 1)[1]) for k in (1, 2, 3)],
    )


def direction(masks: Masks, leaders: Leaders) -> list[int]:
    """Apply the held-out votes to each example."""
    result = []
    for i in range(32):
        yes = [masks.get(f, (0, 0)) for f in leaders[fold(i)]]
        result.append(sign(sum(((p >> i) & 1) - ((q >> i) & 1) for p, q in yes)))
    return result


def margin(a: Row, b: Row, top: list[Frame], *, vote: bool = False) -> Fraction:
    """Use exact proportions for the cancellation check."""
    if not a.uses or not b.uses:
        return Fraction()
    gaps = [Fraction(b.single[f], b.uses) - Fraction(a.single[f], a.uses) for f in top]
    return sum((Fraction(sign(g)) if vote else g for g in gaps), Fraction())


def association(row: Row, other: int, freq: list[int]) -> float:
    """Co-uses per geometric mean of total occurrences."""
    return (
        row.near[other] / (row.uses * freq[other]) ** 0.5
        if row.uses and freq[other]
        else 0.0
    )


def shared(a: Row, b: Row) -> Fraction:
    """Jaccard of actual joint frames."""
    return Fraction(
        len(a.joint.keys() & b.joint.keys()), len(a.joint.keys() | b.joint.keys()) or 1
    )


def pairing(
    pairs: list[Pair],
    rows: dict[int, Row],
    isolated: dict[int, Row],
    leaders: Leaders,
    freq: list[int],
) -> None:
    """Compare the true and exchanged assignments with the identical endpoints."""
    options: dict[str, list[int]] = defaultdict(list)
    swaps: dict[str, list[int]] = defaultdict(list)
    for i in range(0, 32, 2):
        (a, b), (c, d) = pairs[i : i + 2]
        top = leaders[fold(i)]
        scores: dict[str, list[float | Fraction]] = defaultdict(list)
        for x, y in [(a, b), (a, d), (c, d), (c, b)]:
            scores["gap"].append(margin(rows[x], rows[y], top))
            scores["vote"].append(margin(rows[x], rows[y], top, vote=True))
            scores["near"].append(association(rows[x], y, freq))
            scores["isolated"].append(shared(isolated[x], isolated[y]))
        for name, (p, q, r, s) in scores.items():
            options[name].extend([(p > q) - (p < q), (r > s) - (r < s)])
            swaps[name].append((p + r > q + s) - (p + r < q + s))
    for name, choices in options.items():
        print(name, summary(choices), summary(swaps[name]), swaps[name])
    print(
        "near to isolated",
        compare(options["near"], options["isolated"]),
        compare(swaps["near"], swaps["isolated"]),
    )


def rank(scores: dict[int, Fraction], answer: int) -> int:
    """Use last place in ties. Zero denotes absent."""
    if answer not in scores:
        return 0
    return sum(v >= scores[answer] for v in scores.values())


@dataclass
class Corpus:
    """Index metadata and lookup for the specified questions."""

    index: Path
    words: list[str]
    freq: list[int]
    lookup: dict[str, int]


def log_choose(n: int, k: int) -> float:
    """Log of the number of size-k subsets of n items."""
    return (
        math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
        if 0 <= k <= n
        else -math.inf
    )


def chance(n: int, k: int, place: int) -> float:
    """Chance of top ten in k items given the answer is retained."""
    if not place or not k:
        return 0.0
    return sum(
        math.exp(
            log_choose(place - 1, j)
            + log_choose(n - place, k - 1 - j)
            - log_choose(n - 1, k - 1)
        )
        for j in range(10)
    )


def extract(
    data: Corpus, leaders: Leaders, rows: dict[int, Row]
) -> dict[Frame, Counter[int]]:
    """Count candidate uses directly in the index with no choice list."""
    index, words = data.index, data.words
    targets = {w for top in leaders for f in top for w in f if w}
    out = WORK / f"{index.parent.name}.counts"
    scan(index, len(words), targets, out, "count")
    columns: dict[Frame, Counter[int]] = defaultdict(Counter)
    for t, w, left, right in records(out, 4):
        if left:
            columns[(t, 0)][w] = left
        if right:
            columns[(0, t)][w] = right
    for top in leaders:
        for f in top:
            if any(columns[f][w] != r.single[f] for w, r in rows.items()):
                raise ValueError("Neighbor counts disagree")
    return columns


def retrieval(
    data: Corpus, pairs: list[Pair], rows: dict[int, Row], leaders: Leaders
) -> None:
    """Compare candidate sets and ranks at fixed association."""
    columns = extract(data, leaders, rows)
    uniform = reserved = survivors = 0.0
    ranks: dict[str, list[int]] = defaultdict(list)
    for i, (x, y) in enumerate(pairs):
        row = rows[x]
        top = leaders[fold(i)]
        # Squaring removes root rounding. The base denominator is constant.
        raw = {w: Fraction(n * n, data.freq[w]) for w, n in row.near.items()}
        rarer = {w: v for w, v in raw.items() if data.freq[w] < row.uses}
        selected = {
            w: v
            for w, v in raw.items()
            if sum(
                sign(columns[f][w] * row.uses - row.single[f] * data.freq[w])
                for f in top
            )
            > 0
        }
        rarest = {
            w: raw[w]
            for w in sorted(raw, key=lambda w: (data.freq[w], w))[: len(selected)]
        }
        conditional = chance(len(raw), len(selected), rank(raw, y))
        uniform += conditional * len(selected) / (len(raw) or 1)
        reserved += conditional
        survivors += conditional * (y in selected)
        trace = []
        for label, pool in [
            ("raw", raw),
            ("rare", rarer),
            ("origin", selected),
            ("rarest", rarest),
        ]:
            n = rank(pool, y)
            ranks[label].append(n)
            trace.append((len(pool), n))
        print(
            data.words[x],
            data.words[y],
            trace,
            [
                data.words[w]
                for w in sorted(selected, key=selected.__getitem__, reverse=True)[:3]
            ],
        )
    print("chance", uniform, reserved, survivors)
    report(ranks, len(data.words) - 1)


def report(ranks: dict[str, list[int]], size: int) -> None:
    """Report nested cutoffs, counting gains and losses separately."""
    for threshold in [1, 10, 100, size]:
        hits = {k: [int(0 < n <= threshold) for n in v] for k, v in ranks.items()}
        print(
            threshold,
            {k: sum(v) for k, v in hits.items()},
            "raw to origin",
            compare(hits["raw"], hits["origin"]),
            "rare to origin",
            compare(hits["rare"], hits["origin"]),
        )


def load(corpus: str, transfer: Transfer | None) -> Corpus:
    """Allocate distinct zero-count codes for unseen words."""
    index = ROOT / corpus / "index"
    words = (index / "words").read_text(encoding="utf-8").splitlines()
    counts = array("I")
    counts.frombytes((index / "counts").read_bytes())
    freq = [counts[i + 1] - counts[i] for i in range(len(words))]
    prompts = SOURCE.read_text(encoding="utf-8").split()
    want = set(prompts) | {s for top in transfer or [] for f in top for s in f}
    lookup = {w: i for i, w in enumerate(words) if w in want}
    for w in sorted(want - lookup.keys()):
        lookup[w] = len(words)
        words.append(w)
        freq.append(0)
    print(corpus, len(counts) - 2)
    return Corpus(index, words, freq, lookup)


def run(corpus: str, transfer: Transfer | None, *, reuse: bool) -> Transfer:
    """Score one corpus and return its leaders by spelling."""
    data = load(corpus, transfer)
    codes = [data.lookup[w] for w in SOURCE.read_text(encoding="utf-8").split()]
    pairs = list(zip(codes[::2], codes[1::2], strict=True))
    out = WORK / f"{corpus}.bin"
    if not reuse:
        scan(data.index, len(data.words), set(codes), out, "rows")
    rows, isolated = gather(out, set(codes[::2]))
    if any(rows[w].uses != data.freq[w] for w in set(codes)):
        raise ValueError("Incomplete scan")
    leaders = assess(data, pairs, rows, isolated, transfer)
    pairing(pairs, rows, isolated, leaders, data.freq)
    retrieval(data, pairs, rows, leaders)
    return [[(data.words[a], data.words[b]) for a, b in top] for top in leaders]


def assess(
    data: Corpus,
    pairs: list[Pair],
    rows: dict[int, Row],
    isolated: dict[int, Row],
    transfer: Transfer | None,
) -> Leaders:
    """Compare directions across induction methods and corpora."""
    words, freq = data.words, data.freq
    rare = [sign(freq[a] - freq[b]) if freq[a] and freq[b] else 0 for a, b in pairs]
    print("rarer", summary(rare))
    single = decisions(rows, pairs)
    left = {f: p for f, p in single.items() if f[0]}
    print("left", len(left), winners(left, ALL)[0], "both sides", len(single))
    control(single)
    leaders = induce(single, words)
    main = direction(single, leaders)
    print("main", summary(main), main, "from rare", compare(rare, main))
    exchanged = [(x, pairs[i ^ 1][1]) for i, (x, _) in enumerate(pairs)]
    shifted = direction(single, induce(decisions(rows, exchanged), words))
    print("exchanged", summary(shifted), compare(main, shifted))
    reverse = direction(single, induce(single, words, reverse=True))
    print("reversed", summary(reverse))
    if transfer:
        imported = [
            [(data.lookup[a], data.lookup[b]) for a, b in top] for top in transfer
        ]
        foreign = direction(single, imported)
        print("imported", summary(foreign), compare(main, foreign))
    for label, masks in [
        ("isolated", decisions(isolated, pairs)),
        ("joint", decisions(rows, pairs, joint=True)),
    ]:
        print(label, len(masks))
        test = direction(masks, induce(masks, words))
        print(label, summary(test), compare(main, test))
    return leaders


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reuse", action="store_true", help="Reuse first-pass windows")
    args = parser.parse_args()
    first = run("pg19", None, reuse=args.reuse)
    run("wiki", first, reuse=args.reuse)
