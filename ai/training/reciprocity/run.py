"""Test recursive alignment on novel positions, held-out blanks and Meaning probes."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import chain, product
from pathlib import Path
from typing import TYPE_CHECKING

from . import confirm
from .align import (
    Matrix,
    centers,
    derive,
    narrow,
    neighbors,
    ordered,
    origins,
)

if TYPE_CHECKING:
    from .align import Links, Pair, Proofs, Shared

type Challenges = defaultdict[Pair, list[tuple[str, str, tuple[str, ...]]]]
type Blanks = list[tuple[Pair, str, set[str]]]


def challenges(matrix: Matrix, path: Path) -> Challenges:
    """Match each unseen triple to all eligible alternative fills, for evaluation only."""
    bins: defaultdict[int, set[str]] = defaultdict(set)
    for word, count in matrix.uses.items():
        if word.isalpha():
            bins[count.bit_length()].add(word)
    triples: set[tuple[str, str, str]] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        words = line.casefold().split()
        triples.update(
            (left, w, right)
            for left, w, right in zip(words, words[1:], words[2:], strict=False)
            if w.isalpha()
        )
    tasks: Challenges = defaultdict(list)
    counts: Counter[str] = Counter()
    for left, x, right in sorted(triples):
        frame = left, right
        if x not in matrix.uses or left not in matrix.uses or right not in matrix.uses:
            counts["unknown"] += 1
            continue
        joint = matrix.frames.get(frame, Counter())
        if x in joint:
            counts["seen"] += 1
            continue
        after = matrix.after.get(left, Counter()).keys()
        before = matrix.before.get(right, Counter()).keys()
        bucket = bins[matrix.uses[x].bit_length()]
        if x in after and x in before:
            kind, others = "both", (after & before & bucket).difference(joint)
        elif x in after:
            kind, others = "one", (after & bucket) - before
        elif x in before:
            kind, others = "one", (before & bucket) - after
        else:
            counts["neither"] += 1
            continue
        others.remove(x)
        if others:
            tasks[frame].append((kind, x, tuple(others)))
            counts[kind] += 1
        else:
            counts["no alternative"] += 1
    print(len(triples), "distinct triples", dict(counts))
    return tasks


def positional(matrix: Matrix, tasks: Challenges, links: Links) -> None:
    """Count true fills and average the fraction of matched alternatives admitted."""
    counts: Counter[str] = Counter()
    hits: Counter[Pair] = Counter()
    foils: defaultdict[Pair, float] = defaultdict(float)
    for frame, cases in tasks.items():
        side: set[str] = set().union(*origins(matrix, frame, links))
        middle: set[str] = set().union(*centers(matrix, frame, links))
        choices = {"origin": side, "center": middle, "either": side | middle}
        for kind, answer, alternatives in cases:
            counts[kind] += 1
            for mode, offered in choices.items():
                hits[(kind, mode)] += answer in offered
                foils[(kind, mode)] += len(offered.intersection(alternatives)) / len(
                    alternatives
                )
    for (kind, mode), total in hits.items():
        size = counts[kind]
        foil = foils[(kind, mode)]
        print(
            kind,
            mode,
            f"{total}/{size} {total / size:.3%} vs {foil / size:.3%} gap {(total - foil) / size:.3%}",
        )


def winners(scores: dict[str, int]) -> set[str]:
    """Keep all ties, abstaining on an empty candidate set."""
    high = max(scores.values(), default=0)
    return {word for word, value in scores.items() if value == high}


def direct(matrix: Matrix, frame: Pair) -> set[str]:
    """Prefer repeated joint witnesses, then fall back to the weaker signed count."""
    joint = {
        word: count
        for word, count in matrix.frames.get(frame, Counter()).items()
        if word.isalpha()
    }
    if joint:
        return winners(joint)
    left, right = frame
    after = matrix.after.get(left, Counter())
    before = matrix.before.get(right, Counter())
    return winners(
        {
            x: min(after[x], before[x])
            for x in after.keys() & before.keys()
            if x.isalpha()
        }
    )


def blanks(matrix: Matrix, path: Path) -> Blanks:
    """Make the direct tied sets before consulting any learned links."""
    cases: Blanks = []
    for line in path.read_text(encoding="utf-8").splitlines():
        _, _, position, text = line.split("\t")
        words = text.casefold().split()
        i = int(position)
        frame = words[i - 1], words[i + 1]
        cases.append((frame, words[i], direct(matrix, frame)))
    print(
        len(cases),
        "blanks",
        sum(bool(c) for _, _, c in cases),
        "answered",
        sum(len(c) > 1 for _, _, c in cases),
        "ties",
        sum(x not in matrix.uses for _, x, _ in cases),
        "unknown",
    )
    return cases


def complete(matrix: Matrix, cases: Blanks, links: Links) -> None:
    """Break direct ties by the number of distinct single substitutions."""
    total = 0.0
    for frame, answer, tied in cases:
        best = tied
        if len(tied) > 1 and links:
            support = dict.fromkeys(tied, 0)
            for row in chain(
                origins(matrix, frame, links), centers(matrix, frame, links)
            ):
                for word in tied.intersection(row):
                    support[word] += 1
            best = winners(support)
        if answer in best:
            total += 1 / len(best)
    print(f"cloze {total:.2f}/{len(cases)} {total / len(cases):.3%}")


def fallback(matrix: Matrix, cases: Blanks, links: Links) -> None:
    """On abstentions covered by transfer, compare the count from either literal side."""
    size = 0
    transferred = literal = 0.0
    for frame, answer, tied in cases:
        if tied:
            continue
        counts = Counter(
            word
            for row in origins(matrix, frame, links)
            for word in row
            if word.isalpha()
        )
        if not counts:
            continue
        size += 1
        left, right = frame
        direct_counts = matrix.after.get(left, Counter()) + matrix.before.get(
            right, Counter()
        )
        copied = winners(counts)
        single = winners({x: n for x, n in direct_counts.items() if x.isalpha()})
        if answer in copied:
            transferred += 1 / len(copied)
        if answer in single:
            literal += 1 / len(single)
    print("fallback", size, f"credit {transferred:.2f} vs {literal:.2f}")


def control(
    matrix: Matrix,
    pool: Shared,
    direct_links: set[Pair],
    all_links: set[Pair],
    seed: int,
) -> set[Pair]:
    """Replace recursive additions with equally many matched literal candidates."""
    options: defaultdict[tuple[int, int, int], list[Pair]] = defaultdict(list)
    for link in pool.keys() - direct_links:
        options[confirm.group(matrix, pool, link)].append(link)
    chosen = direct_links.copy()
    for key, count in Counter(
        confirm.group(matrix, pool, link) for link in all_links - direct_links
    ).items():
        options[key].sort(
            key=lambda p: sha256(f"{seed}/{p[0]}/{p[1]}".encode()).digest()
        )
        chosen.update(options[key][:count])
    return chosen


def meaning(pairs: set[Pair]) -> None:
    """Count proposed within-pair and cross-pair links on the shared probes."""
    intended: Counter[str] = Counter()
    other: Counter[str] = Counter()
    path = Path("ai/training/meaning/probes.txt")
    for row in path.read_text(encoding="utf-8").splitlines():
        if row:
            kind, a, b, c, d = row.split()
            intended[kind] += (ordered(a, b) in pairs) + (ordered(c, d) in pairs)
            other[kind] += sum(
                ordered(x, y) in pairs for x, y in product((a, b), (c, d))
            )
    print(
        "probes", " ".join(f"{k} {v}/64 vs {other[k]}/128" for k, v in intended.items())
    )


def trace(layers: list[Proofs], pair: Pair) -> None:
    """Print the literal and aligned frames, then follow the one earlier link used."""
    for i in reversed(range(len(layers))):
        if pair in layers[i]:
            first, fx, fy = layers[i][pair]
            print("round", i + 1, pair, first, fx, fy)
            if fx == fy:
                return
            pair = ordered(fx[0], fy[0]) if fx[0] != fy[0] else ordered(fx[1], fy[1])
    print("no link", pair)


def main() -> None:
    """Compare literal anchors, recursive closure and matched expansion."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["brown", "books"])
    parser.add_argument("split", choices=["dev", "test", "cross"])
    parser.add_argument("--trace", nargs=2, type=str.casefold)
    args = parser.parse_args()
    directory = Path("tmp/symbols") / args.corpus
    with (directory / "train.txt").open(encoding="utf-8") as lines:
        matrix = Matrix(lines)
    tasks: Challenges = defaultdict(list)
    cases: Blanks = []
    other = None
    if args.split == "cross" and not args.trace:
        partner = "books" if args.corpus == "brown" else "brown"
        with (directory.parent / partner / "train.txt").open(encoding="utf-8") as lines:
            other = Matrix(lines)
    elif not args.trace:
        tasks = challenges(matrix, directory / f"{args.split}.txt")
        cases = blanks(matrix, directory / f"{args.split}.tsv")
        complete(matrix, cases, neighbors(()))
    for guarded in (False, True):
        pool, left, right = narrow(matrix, guarded=guarded)
        layers = list(derive(pool, left, right))
        print(
            "guard",
            guarded,
            "literal pairs",
            len(pool),
            "additions",
            list(map(len, layers)),
        )
        if args.trace:
            trace(layers, ordered(*args.trace))
            continue
        if other is not None:
            confirm.cross(matrix, other, pool, layers)
            continue
        pairs: set[Pair] = set()
        for i, layer in enumerate(layers, 1):
            pairs.update(layer)
            if i in {1, 2, len(layers)}:
                print("round", i, "pairs", len(pairs))
                links = neighbors(pairs)
                positional(matrix, tasks, links)
                complete(matrix, cases, links)
                meaning(pairs)
                if i == len(layers):
                    fallback(matrix, cases, links)
        if len(layers) < 2:
            continue
        with (directory / f"{args.split}.txt").open(encoding="utf-8") as lines:
            confirm.report(matrix, Matrix(lines), pool, layers)
        for seed in range(3):
            sample = control(matrix, pool, set(layers[0]), pairs, seed)
            print("matched", seed, "replaced", len(pairs - sample))
            links = neighbors(sample)
            positional(matrix, tasks, links)
            complete(matrix, cases, links)
            meaning(sample)


if __name__ == "__main__":
    main()
