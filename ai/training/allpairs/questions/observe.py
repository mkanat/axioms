"""Collect bounded rows and compare the questions on their own answers."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations, groupby
from pathlib import Path

ROOT = Path("tmp/symbols")
DATA = ROOT / "tatoeba"
OUT = ROOT / "allpairs/questions"
OFFSETS = (-2, -1, 1, 2)
FRAMES = [(o,) for o in OFFSETS] + list(combinations(OFFSETS, 2))
NAMES = (
    [f"at{o:+}" for o in OFFSETS]
    + ["share" + ",".join(f"{o:+}" for o in frame) for frame in FRAMES]
    + ["atAll", "shareAll"]
)
TARGETS = [NAMES.index(name) for name in ("at+1", "share+1", "share-1,+1")]
QUESTIONS = range(len(NAMES))
type Matrix = list[bytearray]
type Pair = tuple[int, int]
type Uses = list[list[tuple[int, int, list[str]]]]


def vocabulary() -> dict[str, int]:
    """Count alphabetic training Masses with enough uses."""
    with (DATA / "train.txt").open() as stream:
        counts = Counter(
            w for line in stream for w in line.casefold().split() if w.isalpha()
        )
    return {w: n for w, n in counts.items() if n >= 512}


def collect(words: list[str], split: str, cap: int) -> list[Uses]:
    """Keep row ID, position and source row for each of the first uses."""
    ids = {w: i for i, w in enumerate(words)}
    samples: list[Uses] = [
        [[] for _ in words] for _ in range(2 if split == "train" else 1)
    ]
    with (
        (DATA / f"{split}.txt").open() as rows,
        (DATA / f"{split}.groups").open() as groups,
    ):
        for number, (line, group) in enumerate(zip(rows, groups, strict=True)):
            sample = samples[int(group) % len(samples)]
            row = line.casefold().split()
            for index, word in enumerate(row):
                key = ids.get(word)
                if key is not None and len(sample[key]) < cap:
                    sample[key].append((number, index, row))
    return samples


def observe(words: list[str], uses: Uses, questions: range | list[int]) -> Matrix:
    """Accumulate each k-th occurrence of a context once in each posting list."""
    ids = {w: i for i, w in enumerate(words)}
    n = len(words)
    result = [
        bytearray(n * n) if q in questions else bytearray()
        for q in range(len(OFFSETS) + len(FRAMES))
    ]
    for q in questions:
        table = result[q]
        if q < len(OFFSETS):
            for x, examples in enumerate(uses):
                for _, index, row in examples:
                    j = index + OFFSETS[q]
                    if 0 <= j < len(row) and (y := ids.get(row[j])) is not None:
                        table[n * x + y] += 1
            continue
        frame = FRAMES[q - len(OFFSETS)]
        postings: dict[tuple[tuple[str, ...], int], list[int]] = defaultdict(list)
        for x, examples in enumerate(uses):
            counts = Counter(
                tuple(row[i + d] for d in frame)
                for _, i, row in examples
                if i + frame[0] >= 0 and i + frame[-1] < len(row)
            )
            for context, count in counts.items():
                for level in range(count):
                    previous = postings[(context, level)]
                    for y in previous:
                        table[n * x + y] += 1
                        table[n * y + x] += 1
                    previous.append(x)
    return result


def matched(counts: list[int]) -> list[Pair]:
    """Take successive pairs within each power-of-two count band."""
    result: list[Pair] = []
    for _, group in groupby(range(len(counts)), key=lambda i: counts[i].bit_length()):
        indices = iter(group)
        result.extend(zip(indices, indices, strict=False))
    return result


def sign(delta: int) -> int:
    """Encode an order or tie."""
    return (delta > 0) - (delta < 0)


def decisions(data: Matrix, a: int, b: int) -> list[int]:
    """Compare two flat cell addresses in the same origin row."""
    diff = [row[a] - row[b] for row in data]
    diff.extend((sum(diff[:4]), sum(diff[4:8])))
    return list(map(sign, diff))


def ballots(data: Matrix, x: int, n: int, pairs: list[Pair]) -> list[Pair]:
    """Pack strict decisions into two sets per question."""
    yes = [0] * len(NAMES)
    no = [0] * len(NAMES)
    for j, (y, z) in enumerate(pairs):
        if x in {y, z}:
            continue
        for q, v in enumerate(decisions(data, n * x + y, n * x + z)):
            if v > 0:
                yes[q] |= 1 << j
            elif v < 0:
                no[q] |= 1 << j
    return list(zip(yes, no, strict=True))


def concordance(first: Pair, second: Pair) -> int:
    """Count agreement less disagreement on joint decisions."""
    a, b = first
    c, d = second
    return (
        (a & c).bit_count()
        + (b & d).bit_count()
        - (a & d).bit_count()
        - (b & c).bit_count()
    )


def choose(first: list[Pair], second: list[Pair]) -> list[int]:
    """Select a self-repeating question and three possible proxies."""
    stable = max(QUESTIONS, key=lambda q: concordance(first[q], second[q]))
    transfer = [
        max(
            (q for q in QUESTIONS if q != t),
            key=lambda q, t=t: concordance(first[q], second[t]),
        )
        for t in TARGETS
    ]
    return [stable, *transfer]


def main() -> None:
    """Save observations and question choices before the audit."""
    OUT.mkdir(exist_ok=True, parents=True)
    counts = vocabulary()
    vocab = sorted(counts, key=lambda w: (counts[w], w))
    samples = collect(vocab, "train", 160)
    keep = [i for i in range(len(vocab)) if all(len(s[i]) == 160 for s in samples)]
    words = [vocab[i] for i in keep]
    n = len(words)
    print("vocabulary", len(vocab), n, flush=True)
    tables: list[Matrix] = []
    for half, sample in enumerate(samples):
        data = observe(words, [sample[i] for i in keep], range(14))
        tables.append(data)
        for q, row in enumerate(data):
            (OUT / f"{half}.{q}").write_bytes(row)
    pairs = matched([counts[w] for w in words])
    with (OUT / "choices.tsv").open("w") as stream:
        for x, w in enumerate(words):
            a, b = [ballots(table, x, n, pairs[::2]) for table in tables]
            print(w, counts[w], *choose(a, b), sep="\t", file=stream)


if __name__ == "__main__":
    main()
