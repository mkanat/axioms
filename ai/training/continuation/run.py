"""Evaluate fixed-length visible prefixes, or complete a supplied prefix."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import pairwise
from pathlib import Path
from statistics import median_low
from typing import TYPE_CHECKING

from ai.training.continuation.matrix import END, Matrix

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.continuation.matrix import Row

WIDTH = 5


def _read(path: Path) -> Iterator[Row]:
    with path.open(encoding="utf-8") as lines:
        for line in lines:
            yield tuple(line.casefold().split())


@dataclass
class Next:
    """Fractional credit means a tie cannot gain by its display order."""

    hits: Fraction = Fraction()
    letters: Fraction = Fraction()
    ties: int = 0
    docs: dict[str, Fraction] = field(default_factory=dict)

    def record(self, doc: str, words: Row, target: str) -> None:
        """Accumulate per-document hits for paired comparisons."""
        credit = Fraction(int(target in words), len(words))
        self.hits += credit
        if target.isalpha():
            self.letters += credit
        self.ties += len(words) > 1
        self.docs[doc] = self.docs.get(doc, Fraction()) + credit


def _suffix(matrix: Matrix, prefix: Row, actual: Row, output: Row) -> Counter[str]:
    """Keep surface agreement separate from replay and repeated pairs."""
    pairs = list(pairwise(output))
    novel = not matrix.seen_ending(output)
    exact_text = actual == output and any(w.isalpha() for w in actual)
    return Counter(
        surfaces=len(output),
        novel_frame=int(not matrix.seen_ending((prefix[-1], *output))),
        novel_suffix=int(novel),
        repeated_pair=int(len(pairs) > len(set(pairs))),
        exact=int(actual == output),
        exact_text=int(exact_text),
        exact_new_text=int(exact_text and novel),
        later_hits=sum(
            w == expected and expected.isalpha()
            for w, expected in zip(output[1:], actual[1:], strict=False)
        ),
    )


def reachable(matrix: Matrix, last: str, actual: Row) -> Counter[str]:
    """Check which walks could reproduce a new text ending with ideal choices."""
    counts: Counter[str] = Counter()
    if not any(w.isalpha() for w in actual) or matrix.seen_ending(actual):
        return counts
    if any(w not in matrix.positions for w in actual):
        return counts
    counts["vocabulary"] = 1
    chain = (last, *actual)
    if any(b not in matrix.after[a] for a, b in pairwise((*chain, END))):
        return counts
    counts["adjacency"] = 1
    if any(d not in matrix.positions[w] for d, w in enumerate(reversed(chain))):
        return counts
    counts["offsets"] = 1
    pair = True
    for i, (a, b) in enumerate(pairwise(chain)):
        d = len(actual) - i
        rows = [row for row in matrix.positions[a][d] if row[-d] == b]
        if not rows:
            return counts
        if not i:
            counts["separate"] = 1  # All three walks need this initial witness.
        elif not any(len(r) > d + 1 and r[-d - 2] == chain[i - 1] for r in rows):
            pair = False
    counts["shared"] = 1
    counts["pair"] = int(pair)
    return counts


def evaluate(matrix: Matrix, path: Path) -> None:
    """Reveal only five positions, even when the fifth is the last."""
    naive = median_low(n - WIDTH for n in matrix.lengths if n >= WIDTH)
    totals: Counter[str] = Counter()
    methods: dict[str, Next] = defaultdict(Next)
    lengths: dict[str, Counter[str]] = defaultdict(Counter)
    outputs: dict[str, Counter[str]] = defaultdict(Counter)
    docs = path.with_suffix(".ids").read_text(encoding="utf-8").splitlines()
    for doc, row in zip(docs, _read(path), strict=True):
        if len(row) < WIDTH:
            continue
        prefix, actual = row[:WIDTH], row[WIDTH:]
        target = actual[0] if actual else END
        totals["eligible"] += 1
        totals["alpha"] += target.isalpha()
        totals["unseen_next"] += target != END and target not in matrix.positions
        choices = matrix.choices(prefix)
        if not choices:
            continue
        choices["displaced"] = matrix.choices((*reversed(prefix[:-2]), *prefix[-2:]))[
            "repeated"
        ]
        totals["answered"] += 1
        for name, words in choices.items():
            methods[name].record(doc, words, target)
        first = choices["repeated"][0]
        distances = matrix.distances(prefix, first)
        short = matrix.short(prefix)
        for name, d in {
            "start": naive,
            **distances,
            "brief": len(short["brief"]),
        }.items():
            lengths[name]["absolute_error"] += abs(d - len(actual))
            lengths[name]["exact"] += d == len(actual)
        totals["end_now"] += target == END
        totals["predicted_end"] += first == END
        totals["correct_end"] += first == target == END
        totals["text"] += any(w.isalpha() for w in actual)
        totals["later"] += sum(w.isalpha() for w in actual[1:])
        tails = matrix.bounded(prefix, first, distances["origins"])
        free = matrix.free(first)
        if free is None:
            totals["cycles"] += 1
        else:
            tails["free"] = free
        for name, output in {"actual": actual, **tails, **short}.items():
            outputs[name].update(_suffix(matrix, prefix, actual, output))
        totals.update(reachable(matrix, prefix[-1], actual))

    print(dict(totals))
    _report_next(methods)
    print("distance  absolute_error_sum  exact")
    for name, counts in lengths.items():
        print(name, counts["absolute_error"], counts["exact"])
    for name, counts in outputs.items():
        print(name, dict(counts))


def _report_next(methods: dict[str, Next]) -> None:
    print("next  hits  alphabetic_hits  ties  docs_won_lost_tied_vs_last")
    baseline = methods["last"].docs
    for name, score in methods.items():
        diff = [score.docs[doc] - value for doc, value in baseline.items()]
        print(
            name,
            f"{float(score.hits):.2f}",
            f"{float(score.letters):.2f}",
            score.ties,
            sum(v > 0 for v in diff),
            sum(v < 0 for v in diff),
            diff.count(Fraction()),
        )


def complete(matrix: Matrix, prefix: Row) -> None:
    """Display the tied options, predicted distance and alternative endings."""
    choices = matrix.choices(prefix)
    if not choices:
        print("Cannot align the last Mass.")
        return
    for name, top in choices.items():
        display = [w or "(End)" for w in top[:8]]
        if len(top) > len(display):
            display.append(f"… ({len(top)} tied)")
        print(name, *display)
    first = choices["repeated"][0]
    distances = matrix.distances(prefix, first)
    print("Predicted remaining positions", distances)
    free = matrix.free(first)
    print("free", "(cycle)" if free is None else " ".join((*free, "(End)")))
    tails = matrix.bounded(prefix, first, distances["origins"])
    tails.update(matrix.short(prefix))
    tails.update(matrix.start(prefix))
    for name, suffix in tails.items():
        origin = "observed" if matrix.seen_ending(suffix) else "novel"
        print(name, origin, *suffix, "(End)")


def main() -> None:
    """Run from the repository root after preparing the shared corpus."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", choices=("brown", "books"), default="brown")
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    parser.add_argument("--prefix", help="space-tokenized prefix")
    args = parser.parse_args()
    root = Path("tmp/symbols") / args.corpus
    matrix = Matrix(_read(root / "train.txt"))
    if args.prefix is None:
        evaluate(matrix, root / f"{args.split}.txt")
    else:
        complete(matrix, tuple(args.prefix.casefold().split()))


if __name__ == "__main__":
    main()
