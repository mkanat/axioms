"""Freeze word substitutions, construct all subsets and replay the blind review."""

from __future__ import annotations

import argparse
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from math import comb, fsum
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

ROOT = Path(__file__).parent
BROWN = Path("tmp/symbols/brown")
WORK = Path("tmp/mobility-compose")
VOWELS = "aeiou"
SINGLES = (1, 2, 4)
JOINT = (3, 5, 6, 7)
type Map = dict[str, tuple[str, float]]
type Triple = tuple[int, int, int]


def rows(name: str) -> list[list[str]]:
    """Read the tokenized sentences without the other experiments' blanks."""
    return [
        line.split()
        for line in (BROWN / f"{name}.txt").read_text(encoding="utf-8").splitlines()
    ]


def learn(train: list[list[str]]) -> Map:
    """Overlap of joint positions at offsets +1 and -1 from the two origins."""
    count = Counter[str]()
    frames: dict[str, set[tuple[str, str]]] = defaultdict(set)
    for row in train:
        for a, w, b in zip(
            ["<Start>", *row[:-1]], row, [*row[1:], "<End>"], strict=True
        ):
            if w.islower() and w.isalpha():
                count[w] += 1
                frames[w].add((a, b))
    index: dict[tuple[str, str], set[str]] = defaultdict(set)
    for w, n in count.items():
        if n >= 50:
            for pair in frames[w]:
                index[pair].add(w)
    mapping: Map = {}
    for w, n in count.items():
        if n < 50:
            continue
        matches = Counter(
            other for pair in frames[w] for other in index[pair] if other != w
        )
        if matches:
            score, word, shared = max(
                (s / (len(frames[w]) + len(frames[v]) - s), v, s)
                for v, s in matches.items()
            )
            if shared >= 5 and score >= 0.035:
                mapping[w] = word, score
    return mapping


@dataclass(frozen=True)
class Case:
    """One held sentence and its fixed three changes."""

    split: str
    number: int
    doc: str
    edits: Triple
    original: list[str]
    changed: list[str]
    unseen: tuple[bool, ...]
    apart: tuple[bool, ...]

    def sentence(self, mask: int) -> str:
        """Render one mask without altering the source."""
        words = self.original.copy()
        for k, i in enumerate(self.edits):
            if (1 << k) & mask:
                words[i] = self.changed[i]
        return " ".join(words)


def challenge(row: list[str], changed: list[str], t: Triple) -> bool:
    """Identify potential article collisions from initial letters alone."""
    return any(
        j == i + 1
        and row[i] == "the"
        and changed[i] == "a"
        and row[j][0] not in VOWELS
        and changed[j][0] in VOWELS
        for i, j in combinations(t, 2)
    )


def population(
    split: str, mapping: Map, distances: dict[tuple[str, str], set[int]]
) -> list[Case]:
    """Choose positions only after freezing the substitution map."""
    docs = (BROWN / f"{split}.ids").read_text(encoding="utf-8").splitlines()
    eligible = []
    for number, (row, doc) in enumerate(zip(rows(split), docs, strict=True)):
        if not 6 <= len(row) <= 28 or row[-1] not in {".", "!", "?"}:
            continue
        scores = {
            i: mapping[w][1]
            for i, w in enumerate(row)
            if w in mapping and mapping[w][1] >= (0.05 if split == "test" else 0.035)
        }
        changed = [mapping[w][0] if i in scores else w for i, w in enumerate(row)]
        options: list[tuple[float, float, int, Triple]] = []
        for t in combinations(scores, 3):
            i, j, k = t
            if min(j - i, k - j) != 1 or len({row[x] for x in t}) < 3:
                continue
            if split == "test":
                if any(
                    b - a in distances.get((changed[a], changed[b]), set())
                    for a, b in combinations(t, 2)
                ):
                    continue
            elif not challenge(row, changed, t):
                continue
            options.append(
                (-min(scores[x] for x in t), -sum(scores[x] for x in t), k - i, t)
            )
        if options:
            edits = min(options)[3]
            unseen = tuple(
                b - a not in distances.get((changed[a], changed[b]), set())
                for a, b in combinations(edits, 2)
            )
            apart = tuple(
                (changed[a], changed[b]) not in distances
                and (changed[b], changed[a]) not in distances
                for a, b in combinations(edits, 2)
            )
            eligible.append(
                Case(split, number, doc, edits, row, changed, unseen, apart)
            )
    return eligible


def cases() -> list[list[Case]]:
    """Index witnesses for replacement pairs independently of held sentences."""
    train = rows("train")
    mapping = learn(train)
    targets = {v for v, _ in mapping.values()}
    distances: dict[tuple[str, str], set[int]] = defaultdict(set)
    for row in train:
        for i, j in combinations([i for i, w in enumerate(row) if w in targets], 2):
            distances[(row[i], row[j])].add(j - i)
    return [population(name, mapping, distances) for name in ("test", "dev")]


def draws(n: int) -> Iterator[int]:
    """Repeatable uniform draws with replacement from a finite population."""
    rng = random.Random(20270101)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - Repeatable sampling.
    while True:
        yield rng.randrange(n)


def assignments(
    test: list[Case], dev: list[Case]
) -> Iterator[tuple[str, list[tuple[Case, int]]]]:
    """Put at most one variant per source row in a reader's pack."""
    order: dict[int, None] = {}
    for i in draws(len(test)):
        order[i] = None
        if len(order) == len(test):
            break
    sample = [*dev, *(test[i] for i in order)]
    rng = random.Random(20270102)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - Repeatable blinding.
    for start in range(0, len(sample), 150):
        packs: list[list[tuple[Case, int]]] = [[] for _ in range(7)]
        for case in sample[start : start + 150]:
            for pack, mask in zip(packs, rng.sample(range(1, 8), 7), strict=True):
                pack.append((case, mask))
        for j, pack in enumerate(packs):
            rng.shuffle(pack)
            yield f"{start // 150 + 1}{'abcdefg'[j]}", pack


def packs(test: list[Case], dev: list[Case]) -> Iterator[tuple[str, list[str]]]:
    """Deduplicate identical sentences before reading."""
    seen: set[str] = set()
    for name, pack in assignments(test, dev):
        out = []
        for case, mask in pack:
            text = case.sentence(mask)
            if text not in seen:
                seen.add(text)
                out.append(text)
        yield name, out


def judgments(test: list[Case], dev: list[Case]) -> tuple[dict[str, str], set[str]]:
    """Check both readers and ensure all splits and uncertainties had a review."""
    inputs = {
        f"{name}{i:03}": text
        for name, items in packs(test, dev)
        for i, text in enumerate(items, 1)
    }
    review = {
        line.split()[0]: line.split()[1]
        for line in (ROOT / "review.tsv").read_text(encoding="utf-8").splitlines()
    }
    scores: dict[str, str] = {}
    agreement = 0
    unanimous: set[str] = set()
    for line in (ROOT / "readers.tsv").read_text(encoding="utf-8").splitlines():
        key, x, y = line.split()
        text = inputs.pop(key)
        agreement += x == y
        if x == y and x != "U":
            unanimous.add(text)
            label = x
        else:
            label = review.pop(key)
        if not {label, x, y} <= {"P", "F", "U"}:
            raise ValueError("Invalid decision")
        scores[text] = label
    if review or inputs:
        raise ValueError("Unmatched reviews or omitted inputs")
    print("Reader agreement", agreement, len(scores))
    return scores, unanimous


def tail(n: int, k: int, p: float) -> float:
    """Probability of at most k failures in n draws."""
    return fsum(comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k + 1))


def limit(n: int, k: int, target: float) -> float:
    """Invert an exact cumulative binomial probability by bisection."""
    if k < 0:
        return 0.0
    if k == n:
        return 1.0
    a, b = 0.0, 1.0
    for _ in range(55):
        mid = (a + b) / 2
        if tail(n, k, mid) > target:
            a = mid
        else:
            b = mid
    return (a + b) / 2


def report(
    sample: list[Case],
    scores: dict[str, str],
    unanimous: set[str],
    *,
    planned: bool = False,
) -> None:
    """Summarize attempted outputs and conditional failures."""
    print(
        sample[0].split,
        "draws / rows / documents",
        len(sample),
        len({c.number for c in sample}),
        len({c.doc for c in sample}),
    )
    counts: Counter[tuple[int, str]] = Counter()
    predictions: Counter[tuple[bool, str]] = Counter()
    outcomes: Counter[str] = Counter()
    failures: dict[str, list[int]] = defaultdict(list)
    row_status: dict[int, str] = {}
    novelty: Counter[tuple[bool, str]] = Counter()
    subsets: dict[str, Counter[str]] = defaultdict(Counter)
    for case in sample:
        labels = ["exact", *(scores[case.sentence(m)] for m in range(1, 8))]
        for m, label in enumerate(labels):
            counts[(m.bit_count(), label)] += 1
        for mask in JOINT:
            predicts = all(labels[b] == "P" for b in SINGLES if b & mask)
            predictions[(predicts, labels[mask])] += 1
        if all(labels[b] == "P" for b in SINGLES):
            combo = "".join(labels[m] for m in JOINT)
            outcomes[combo] += 1
            outcome = "F" if "F" in combo else "U" if "U" in combo else "P"
            row_status[case.number] = outcome
            if all(case.sentence(m) in unanimous for m in range(1, 8)):
                subsets["unanimous"][outcome] += 1
            if all(case.sentence(m) in unanimous for m in SINGLES):
                both = any(
                    labels[m] == "F" and case.sentence(m) in unanimous for m in JOINT
                )
                subsets["singles agree"]["both fail" if both else "other"] += 1
            if all(case.apart):
                subsets["never together"][outcome] += 1
            if all(case.unseen):
                subsets["unseen offsets"][outcome] += 1
            failures[case.doc].append(int("F" in combo))
            for m, apart in zip(JOINT[:-1], case.apart, strict=True):
                novelty[(apart, labels[m])] += 1
    n = outcomes.total()
    k = sum(map(sum, failures.values()))
    unclear = sum(v for s, v in outcomes.items() if "F" not in s and "U" in s)
    print("All outcomes", counts)
    print("Predicted pass vs observed", predictions)
    print(
        "All singles pass / distinct rows / documents",
        n,
        len(row_status),
        len(failures),
    )
    print("All singles pass, pair novelty vs observed", novelty)
    print("Combined masks 3 5 6 7", outcomes)
    print("At least one failure / unresolved", k, unclear)
    print(
        "Failed rows / documents",
        sum(x == "F" for x in row_status.values()),
        sum(any(a) for a in failures.values()),
    )
    print("Conditional subsets", dict(subsets))
    if planned:
        inference(failures, n, k, unclear)


def inference(failures: dict[str, list[int]], n: int, k: int, unclear: int) -> None:
    """Summarize sampling uncertainty for the planned test alone."""
    omit = [(k - sum(v)) / (n - len(v)) for v in failures.values()]
    print("Leave one document out", min(omit), max(omit))
    for x in sorted({k, k + unclear}):
        print("95% exact interval", limit(n, x - 1, 0.975), limit(n, x, 0.025))
        print("One-sided tails at 5%", tail(n, x, 0.05), 1 - tail(n, x - 1, 0.05))


def overlap(test: list[Case], dev: list[Case]) -> None:
    """Check whether the deliberately stressed edits enter the primary test."""
    following = {
        c.original[i + 1]
        for c in dev
        for i in c.edits
        if c.original[i] == "the"
        and i + 1 in c.edits
        and c.original[i + 1][0] not in VOWELS
        and c.changed[i + 1][0] in VOWELS
    }
    common = {c.original[i] for c in test for i in c.edits} & following
    print(
        "Article challenges in test",
        sum(challenge(c.original, c.changed, c.edits) for c in test),
    )
    print("Shared following-word edits", len(common), len(following))
    print(
        "Test rows with such edits",
        sum(any(c.original[i] in common for i in c.edits) for c in test),
    )


def analyze(test: list[Case], dev: list[Case]) -> None:
    """Apply the predeclared stopping rule using single edits only."""
    scores, unanimous = judgments(test, dev)
    overlap(test, dev)
    print("Planned sample")
    n = 0
    sample = []
    for i in draws(len(test)):
        c = test[i]
        sample.append(c)
        n += all(scores[c.sentence(m)] == "P" for m in SINGLES)
        if n == 320:
            break
    print("Null tails", tail(n, 8, 0.05), 1 - tail(n, 24, 0.05))
    print("Power", tail(n, 8, 0.01), 1 - tail(n, 24, 0.10))
    report(sample, scores, unanimous, planned=True)
    print("Census")
    report(test, scores, unanimous)
    print("Challenge")
    report(dev, scores, unanimous)


def main() -> None:
    """Generate blind inputs or replay saved decisions."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true")
    args = parser.parse_args()
    test, dev = cases()
    print("Test, challenge", len(test), len(dev))
    if args.prepare:
        WORK.mkdir(parents=True, exist_ok=True)
        ids: dict[str, str] = {}
        for name, items in packs(test, dev):
            ids.update({text: f"{name}{i:03}" for i, text in enumerate(items, 1)})
            out = "".join(f"{i:03} {text}\n" for i, text in enumerate(items, 1))
            (WORK / f"{name}.txt").write_text(out, encoding="utf-8")
        lines = []
        for c in [*test, *dev]:
            ids_by_mask = [ids[c.sentence(m)] for m in (*SINGLES, *JOINT)]
            lines.append(
                "\t".join([c.split, str(c.number), c.doc, *ids_by_mask]) + "\n"
            )
        (WORK / "manifest.tsv").write_text("".join(lines), encoding="utf-8")
    else:
        analyze(test, dev)


if __name__ == "__main__":
    main()
