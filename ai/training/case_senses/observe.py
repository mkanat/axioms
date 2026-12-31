"""Collect balanced capitalization examples from distinct articles."""

from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from heapq import heappush, heappushpop
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.prepare import ROOT, number

if TYPE_CHECKING:
    from collections.abc import Iterator

WIKI = ROOT / "wiki"
OUT = ROOT / "case_senses"
N = 24
HOLD = 4
type Frame = tuple[str, str]


class Use(NamedTuple):
    """An occurrence and its two signed positions."""

    row: int
    index: int
    frame: Frame


class Word(NamedTuple):
    """The balanced observation and evaluation sets for one pair of Masses."""

    lower: list[Use]
    upper: list[Use]
    test_lower: list[Use]
    test_upper: list[Use]
    band: tuple[int, int]


def candidates() -> dict[str, str]:
    """Eliminate forms too rare to supply the minimum capitalized uses."""
    counts: Counter[str] = Counter()
    with (WIKI / "train.txt").open(encoding="utf-8") as stream:
        for row in stream:
            words = row.split()
            counts.update(
                w
                for i, w in enumerate(words[1:-1], 1)
                if w.istitle() and words[i - 1].islower() and words[i + 1].islower()
            )
    return {
        form: w.lower()
        for w, n in counts.items()
        if n >= N + HOLD and len(w) >= 3 and w.isascii() and w.isalpha()
        for form in (w, w.lower())
    }


def articles(part: str) -> Iterator[tuple[str, int, list[str]]]:
    """Take only the first occurrence of each case-folded paragraph."""
    seen: set[bytes] = set()
    with (
        (WIKI / f"{part}.txt").open(encoding="utf-8") as stream,
        (WIKI / f"{part}.ids").open(encoding="utf-8") as ids,
    ):
        for i, (doc, row) in enumerate(zip(ids, stream, strict=True)):
            digest = sha256(row.casefold().encode()).digest()
            if digest not in seen:
                seen.add(digest)
                yield doc.strip(), i, row.split()


def observations(part: str, forms: dict[str, str]) -> Iterator[tuple[str, str, Use]]:
    """Keep one case per article, selected without reference to capitalization."""
    pending: dict[str, list[tuple[str, Use]]] = defaultdict(list)
    previous = ""
    for doc, row, words in articles(part):
        if previous and previous != doc:
            seed = number(previous)
            for choices in pending.values():
                yield previous, *choices[seed % len(choices)]
            pending.clear()
        previous = doc
        for i, w in enumerate(words[1:-1], 1):
            if w not in forms:
                continue
            left, right = words[i - 1], words[i + 1]
            if (
                left.isalpha()
                and right.isalpha()
                and left.islower()
                and right.islower()
            ):
                pending[forms[w]].append((w, Use(row, i, (left, right))))
    if previous:
        seed = number(previous)
        for choices in pending.values():
            yield previous, *choices[seed % len(choices)]


def sample() -> dict[str, Word]:
    """Split the WikiText training articles before comparing any positions."""
    forms = candidates()
    uses: dict[tuple[bool, str], list[tuple[int, Use]]] = defaultdict(list)
    sizes: Counter[str] = Counter()
    previous = ""
    held = False
    for doc, form, use in observations("train", forms):
        if doc != previous:
            held = number("hold/" + doc) % 3 == 0
            previous = doc
        if not held:
            sizes[form] += 1
        bucket = uses[(held, form)]
        element = (-number(form.lower() + "/" + doc), use)
        if len(bucket) < (HOLD if held else N):
            heappush(bucket, element)
        else:
            heappushpop(bucket, element)
    words: dict[str, Word] = {}
    for root in sorted(set(forms.values())):
        lo, hi = uses[(False, root)], uses[(False, root.title())]
        a, b = uses[(True, root)], uses[(True, root.title())]
        if min(len(lo), len(hi)) >= N and min(len(a), len(b)) >= HOLD:
            words[root] = Word(
                [u for _, u in sorted(lo, reverse=True)],
                [u for _, u in sorted(hi, reverse=True)],
                [u for _, u in sorted(a, reverse=True)],
                [u for _, u in sorted(b, reverse=True)],
                (sizes[root].bit_length(), sizes[root.title()].bit_length()),
            )
    return words


def separation(w: Word) -> int:
    """Excess signed matches within a case over those across cases, scaled exactly."""
    n = len(w.lower)
    total = 0
    for side in (0, 1):
        a = Counter(u.frame[side] for u in w.lower)
        b = Counter(u.frame[side] for u in w.upper)
        same = sum(v * (v - 1) for values in (a, b) for v in values.values())
        other = sum(v * b[k] for k, v in a.items())
        total += n * same - 2 * (n - 1) * other
    return total


def signed(group: list[Use]) -> set[tuple[int, str]]:
    """Distinct signed positions of neighbors within one case."""
    return {(i, t) for u in group for i, t in enumerate(u.frame)}


def overlap(word: Word) -> Fraction:
    """Compare sets of distinct signed neighbor positions."""
    a, b = signed(word.lower), signed(word.upper)
    return Fraction(len(a & b), len(a | b))


def panel(words: dict[str, Word], *, distinct: bool = False) -> list[tuple[str, str]]:
    """Match high and low quartile words on both article support bands."""

    def band(w: Word) -> tuple[int, ...]:
        if distinct:
            return (*w.band, len(signed(w.lower)) // 5, len(signed(w.upper)) // 5)
        return w.band

    if distinct:
        ordered = sorted(words, key=lambda x: (-overlap(words[x]), x))
    else:
        ordered = sorted(words, key=lambda x: (separation(words[x]), x))
    cut = len(ordered) // 4
    controls: dict[tuple[int, ...], list[str]] = defaultdict(list)
    for x in sorted(ordered[:cut], key=number):
        controls[band(words[x])].append(x)
    pairs: list[tuple[str, str]] = []
    for x in sorted(ordered[-cut:], key=number):
        options = controls[band(words[x])]
        if options:
            pairs.append((x, options.pop()))
    print("Eligible", len(ordered), "in each extreme", cut, "matched", len(pairs))
    return pairs


def expanded(words: dict[str, Word]) -> dict[str, Word]:
    """Keep each word's largest even balanced sample, preserving earlier rows."""
    forms = {s: x for x in words for s in (x, x.title())}
    rows: dict[str, list[tuple[int, Use]]] = defaultdict(list)
    for doc, form, use in observations("train", forms):
        if number("hold/" + doc) % 3:
            rows[form].append((number(form.lower() + "/" + doc), use))
    full: dict[str, Word] = {}
    for x, w in words.items():
        a, b = rows[x], rows[x.title()]
        n = 2 * (min(len(a), len(b)) // 2)
        lo = [u for _, u in sorted(a)[:n]]
        hi = [u for _, u in sorted(b)[:n]]
        if lo[:N] != w.lower or hi[:N] != w.upper:
            raise ValueError(f"Changed observations for {x}")
        full[x] = w._replace(lower=lo, upper=hi)
    return full
