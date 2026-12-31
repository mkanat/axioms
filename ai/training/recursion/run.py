"""Recompute Mobility with similar origins, then test one missing Mass."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import pairwise
from pathlib import Path

type Pair = tuple[str, str]
type Groups = dict[str, str]
type Rows = dict[Pair, Counter[str]]
type Ranking = dict[str, tuple[int, ...]]


@dataclass
class Matrix:
    """Position counts at -1 and +1 and actual rows where the two coincide."""

    frequency: Counter[str]
    before: dict[str, Counter[str]]
    after: dict[str, Counter[str]]
    rows: Rows


def observe(path: Path) -> Matrix:
    """Keep all Masses as origins. Only alphabetic Masses can fill these blanks."""
    before: dict[str, Counter[str]] = defaultdict(Counter)
    after: dict[str, Counter[str]] = defaultdict(Counter)
    rows: Rows = defaultdict(Counter)
    frequency: Counter[str] = Counter()
    with path.open(encoding="utf-8") as source:
        for line in source:
            words = line.casefold().split()
            frequency.update(words)
            for left, right in pairwise(words):
                before[right][left] += 1
                after[left][right] += 1
            for index in range(1, len(words) - 1):
                if words[index].isalpha():
                    rows[(words[index - 1], words[index + 1])][words[index]] += 1
    return Matrix(frequency, before, after, rows)


def strongest(counts: Counter[str], groups: Groups) -> frozenset[str]:
    """Take every tied most frequent origin after realignment."""
    pooled: Counter[str] = Counter()
    for word, count in counts.items():
        pooled[groups.get(word, word)] += count
    highest = max(pooled.values())
    return frozenset(word for word, count in pooled.items() if count == highest)


def regroup(data: Matrix, previous: Groups) -> Groups:
    """Recompute both sides from observations. A pair can separate again."""
    members: dict[tuple[frozenset[str], frozenset[str]], list[str]] = defaultdict(list)
    for word in data.frequency:
        if word.isalpha() and word in data.before and word in data.after:
            left = strongest(data.before[word], previous)
            right = strongest(data.after[word], previous)
            members[(left, right)].append(word)
    return {
        word: words[0] for words in members.values() if len(words) > 1 for word in words
    }


def shuffle(groups: Groups, frequency: Counter[str], seed: int) -> Groups:
    """Reassign the same group labels within frequency bands [2**k, 2**(k+1))."""
    bands: dict[int, list[str]] = defaultdict(list)
    for word in groups:
        bands[frequency[word].bit_length()].append(word)
    result: Groups = {}
    for words in bands.values():
        order = sorted(
            words, key=lambda w: hashlib.sha256(f"{seed}/{w}".encode()).digest()
        )
        for word, replacement in zip(words, order, strict=True):
            result[word] = groups[replacement]
    return result


def align(rows: Rows, pairs: set[Pair], left: Groups, right: Groups) -> Rows:
    """Pool the training rows on one or both origins, retaining requested pairs."""

    def key(a: str, b: str) -> Pair:
        return left.get(a, a), right.get(b, b)

    index = {key(a, b): Counter[str]() for a, b in pairs}
    for (a, b), counts in rows.items():
        bucket = index.get(key(a, b))
        if bucket is not None:
            bucket.update(counts)
    return {pair: index[key(*pair)] for pair in pairs}


def direct(data: Matrix, pair: Pair, *, either: bool = False) -> Counter[str]:
    """By default, combine counts only if both signed positions have been seen."""
    left, right = pair
    after = data.after.get(left, Counter())
    before = data.before.get(right, Counter())
    candidates = (
        after.keys() | before.keys() if either else after.keys() & before.keys()
    )
    return Counter({w: after[w] + before[w] for w in candidates if w.isalpha()})


def witness_pairs(data: Matrix, pair: Pair, candidates: Counter[str]) -> Counter[str]:
    """Count all combinations of left and right observations for each candidate."""
    left, right = pair
    return Counter({w: data.after[left][w] * data.before[right][w] for w in candidates})


def rank(*stages: Counter[str]) -> Ranking:
    """Prefer earlier evidence. Later stages can resolve ties or add candidates."""
    words = {word for stage in stages for word in stage}
    return {word: tuple(stage[word] for stage in stages) for word in words}


def unique(scores: Ranking) -> Ranking:
    """Make a single proposal or abstain on a tie."""
    best = max(scores.values(), default=())
    top = {word: score for word, score in scores.items() if score == best}
    return top if len(top) == 1 else {}


@dataclass(frozen=True)
class Case:
    """The answer is used only to score a ranking."""

    index: str
    pair: Pair
    answer: str
    doc: str = ""


def questions(path: Path) -> list[Case]:
    """Read internal alphabetic blanks with their two visible origins."""
    cases: list[Case] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        doc, index, position, sentence = line.split("\t")
        words = sentence.casefold().split()
        i = int(position)
        cases.append(Case(index, (words[i - 1], words[i + 1]), words[i], doc))
    return cases


@dataclass
class Results:
    """All counts include misses, unavailable words, and abstentions."""

    cases: int = 0
    tried: int = 0
    offered: int = 0
    ties: int = 0
    reached: int = 0
    first: float = 0
    five: float = 0
    unseen: float = 0
    added: int = 0
    added_first: float = 0

    def record(
        self, scores: Ranking, answer: str, *, new_row: bool, novel: bool
    ) -> None:
        """Credit a tied answer by its share of the remaining places."""
        self.cases += 1
        if not scores:
            return
        self.tried += 1
        self.offered += len(scores)
        best = max(scores.values())
        self.ties += sum(value == best for value in scores.values()) > 1
        if answer not in scores:
            return
        self.reached += 1
        target = scores[answer]
        ahead = sum(value > target for value in scores.values())
        tied = sum(value == target for value in scores.values())
        credit = (ahead == 0) / tied
        self.first += credit
        self.five += min(1, max(0, 5 - ahead) / tied)
        if new_row:
            self.unseen += credit
        if novel:
            self.added += 1
            self.added_first += credit

    def __str__(self) -> str:
        """Print counts with fractional credits rounded only for display."""
        return (
            f"{self.cases} {self.tried} {self.ties} {self.offered} "
            f"{self.reached} {self.first:.2f} "
            f"{self.five:.2f} {self.unseen:.2f} {self.added} {self.added_first:.2f}"
        )


def explain(
    case: Case, rows: Rows, groups: Groups, methods: dict[str, Ranking]
) -> None:
    """Give tied winners and an example of each kind of supporting alignment."""
    print(case)
    selected = {case.answer}
    for method, scores in methods.items():
        best = max(scores.values(), default=())
        winners = sorted(w for w in scores if scores[w] == best)
        print(method, winners[:8], len(winners), best)
        selected.update(winners[:8])
    left, right = case.pair
    shown: set[tuple[str, int]] = set()
    for (a, b), counts in rows.items():
        if groups.get(a, a) == groups.get(left, left) and groups.get(
            b, b
        ) == groups.get(right, right):
            for word in sorted(selected & counts.keys()):
                key = (word, (left != a) + (right != b))
                if key not in shown:
                    print("witness", a, word, b, counts[word])
                    shown.add(key)


def explain_groups(data: Matrix, pair: Pair, previous: Groups, groups: Groups) -> None:
    """Show the evidence that every alternative for a grouped origin shares."""
    sizes = Counter(previous.values())

    def names(counts: Counter[str]) -> list[tuple[str, int]]:
        return [(w, sizes.get(w, 1)) for w in sorted(strongest(counts, previous))]

    for word in pair:
        if word in groups:
            print(
                word,
                "before",
                names(data.before[word]),
                "after",
                names(data.after[word]),
            )


def selection_scores(
    data: Matrix, pair: Pair, word: str, counts: Counter[str]
) -> dict[str, Fraction]:
    """Rank already chosen proposals by support in their two original columns."""
    left, right = data.after[pair[0]], data.before[pair[1]]
    a, b = left[word], right[word]
    x, y = Fraction(a, left.total()), Fraction(b, right.total())
    runner = max((n for w, n in counts.items() if w != word), default=0)
    return {
        "uniform": Fraction(),
        "gap": Fraction(counts[word] - runner),
        "sum": Fraction(a + b),
        "minimum": Fraction(min(a, b)),
        "larger_share": max(x, y),
        "smaller_share": min(x, y),
        "share_sum": x + y,
        "share_product": x * y,
    }


def quota_credit(attempts: list[tuple[Fraction, bool]], quota: int) -> Fraction:
    """Fill one word's quota and split credit exactly at the cutoff."""
    cutoff = sorted(score for score, _ in attempts)[-quota]
    ahead = sum(score > cutoff for score, _ in attempts)
    tied = sum(score == cutoff for score, _ in attempts)
    certain = sum(score > cutoff and hit for score, hit in attempts)
    shared = sum(score == cutoff and hit for score, hit in attempts)
    return certain + Fraction(shared * (quota - ahead), tied)


def compare_documents(
    selected: list[tuple[Case, str]], attempts: dict[Pair, list[tuple[Fraction, bool]]]
) -> None:
    """Keep the same number of guesses per word inside each document too."""
    quotas = Counter((case.doc, word) for case, word in selected)
    hits = Counter(case.doc for case, word in selected if word == case.answer)
    totals: dict[str, Fraction] = defaultdict(Fraction)
    for key, quota in quotas.items():
        totals[key[0]] += quota_credit(attempts[key], quota)
    print(
        "word and document quotas, agreement, share product, documents better/tied/worse",
        hits.total(),
        f"{float(sum(totals.values())):.2f}",
        sum(n > hits[doc] for doc, n in totals.items()),
        sum(n == hits[doc] for doc, n in totals.items()),
        sum(n < hits[doc] for doc, n in totals.items()),
    )
    print(
        "guesses forced by word and document quotas",
        sum(q for k, q in quotas.items() if q == len(attempts[k])),
    )


def compare_selection(
    data: Matrix, cases: list[Case], selected: list[tuple[Case, str]]
) -> None:
    """Match the exact mix of guesses made on agreement using direct evidence."""
    choices: dict[Pair, list[tuple[Fraction, bool]]] = defaultdict(list)
    by_doc: dict[Pair, list[tuple[Fraction, bool]]] = defaultdict(list)
    quotas = Counter(word for _, word in selected)
    for case in cases:
        if case.pair in data.rows:
            continue
        counts = direct(data, case.pair)
        if winner := unique(rank(counts)):
            word = next(iter(winner))
            if word in quotas:
                scores = selection_scores(data, case.pair, word, counts)
                by_doc[(case.doc, word)].append(
                    (scores["share_product"], word == case.answer)
                )
                for method, score in scores.items():
                    choices[(method, word)].append((score, word == case.answer))

    totals: dict[str, Fraction] = defaultdict(Fraction)
    for (method, word), attempts in choices.items():
        totals[method] += quota_credit(attempts, quotas[word])
    print(
        "matched guesses",
        quotas.most_common(3),
        *(f"{name} {float(total):.2f}" for name, total in totals.items()),
    )
    compare_documents(selected, by_doc)


def evaluate(
    data: Matrix, cases: list[Case], groups: Groups, label: str, trace: str
) -> None:
    """Compare the given alignment with direct Mass evidence."""
    pairs = {case.pair for case in cases}
    left_rows = align(data.rows, pairs, groups, {})
    right_rows = align(data.rows, pairs, {}, groups)
    both = align(data.rows, pairs, groups, groups)
    results: dict[str, Results] = defaultdict(Results)
    selected: list[tuple[Case, str]] = []
    for case in cases:
        pair = case.pair
        exact = data.rows.get(pair, Counter())
        independent = direct(data, pair)
        # Keep the three sets of witnesses disjoint.
        one = (left_rows[pair] - exact) + (right_rows[pair] - exact)
        two = both[pair] - one - exact
        methods = {
            "row": rank(exact, one, two),
            "combined": rank(exact, independent, one, two),
        }
        if label in {"0", "2"}:
            # Post hoc comparison. Count all pairs of position witnesses.
            product = witness_pairs(data, pair, independent)
            methods["combined_product"] = rank(exact, product, one, two)
        if not exact:
            # On unseen rows, try abstaining unless both accounts agree.
            proposal = unique(rank(independent))
            if label == "0":
                methods["direct_unique"] = proposal
            elif proposal.keys() == unique(methods["row"]).keys():
                methods["agree"] = proposal
                selected.extend((case, word) for word in proposal)
            else:
                methods["agree"] = {}
        if label == "2" and not exact and (one or two):
            # Test whether a match still helps when both origins change.
            changes = 1 if one else 2
            methods[f"change{changes}_row"] = methods["row"]
            methods[f"change{changes}_direct"] = rank(independent)
            if not independent:
                methods["fallback_row"] = methods["row"]
                methods["fallback_either"] = rank(direct(data, pair, either=True))
        for method, scores in methods.items():
            results[method].record(
                scores,
                case.answer,
                new_row=not exact,
                novel=case.answer not in independent,
            )
        if case.index == trace:
            explain(case, data.rows, groups, methods)
    for method, result in results.items():
        print(label, method, result)
    if label == "2" and not trace:
        compare_selection(data, cases, selected)


def main() -> None:
    """Run fixed passes and a control on the second pass."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=("brown", "books"))
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--trace", default="", help="trace a sentence index")
    args = parser.parse_args()
    root = Path("tmp/symbols") / args.corpus
    data = observe(root / "train.txt")
    cases = questions(root / f"{args.split}.tsv")
    if args.trace:
        cases = [case for case in cases if case.index == args.trace]
        if not cases:
            parser.error("This sentence index has no shared mask")
    print(
        "cases",
        len(cases),
        "unseen answer",
        sum(c.answer not in data.frequency for c in cases),
    )
    print("unseen row", sum(c.pair not in data.rows for c in cases))
    print(
        "pass method cases tried ties offered reached top1 top5 unseen_row_top1 added added_top1"
    )
    groups: Groups = {}
    for step in range(4):
        if step:
            previous = groups
            groups = regroup(data, previous)
            sizes = Counter(groups.values())
            print(
                "grouped",
                len(groups),
                "groups",
                len(sizes),
                "largest",
                max(sizes.values()),
            )
            if args.trace:
                explain_groups(data, cases[0].pair, previous, groups)
        evaluate(data, cases, groups, str(step), args.trace)
        if step == 2 and not args.trace:
            for seed in range(5):
                control = shuffle(groups, data.frequency, seed)
                evaluate(data, cases, control, f"shuffled{seed}", "")


if __name__ == "__main__":
    main()
