"""Transfer learned changes of order to new pairs in two unseen article groups."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.reversal.discover import (
    SCRATCH,
    SPLITS,
    evidence,
    learn,
    read,
    rows,
    split,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Hashable, Iterator
    from pathlib import Path

    from ai.training.reversal.discover import Evidence, Rule


type Words = tuple[str, ...]
type Band = tuple[int, int, int]


@dataclass(frozen=True, slots=True)
class Shift:
    """A pair of endpoints and the direction in which to move them."""

    x: str
    y: Words
    forward: bool

    def alternatives(self, rule: Rule) -> tuple[Words, Words, Words]:
        """Change both order and surrounding Masses, then each alone."""
        x, y = self.x, self.y
        if self.forward:
            return ((*y, rule.n, x), (rule.p, *y, rule.m, x), (x, rule.n, *y))
        return ((rule.p, x, rule.m, *y), (x, rule.n, *y), (rule.p, *y, rule.m, x))

    def original(self, rule: Rule) -> Words:
        """Construct the phrase required for a direct source observation."""
        return (
            (rule.p, self.x, rule.m, *self.y)
            if self.forward
            else (*self.y, rule.n, self.x)
        )

    def one(self, rule: Rule) -> Words:
        """Move only the Mass nearest the midpoint."""
        if self.forward:
            return (self.y[0], rule.n, self.x, *self.y[1:])
        return (*self.y[:-1], rule.p, self.x, rule.m, self.y[-1])


def upper(word: str) -> bool:
    """Check the written form alone."""
    return word[0].isupper() and word.isalpha()


def eligible_x(word: str, common: set[str]) -> bool:
    """Check whether the written form can occupy the variable X position."""
    return word.isalpha() and not upper(word) and word.casefold() not in common


def spans(row: list[str]) -> Iterator[tuple[int, int]]:
    """Enumerate maximal consecutive runs of upper-initial Masses."""
    i = 0
    while i < len(row):
        if not upper(row[i]):
            i += 1
            continue
        j = i + 1
        while j < len(row) and upper(row[j]):
            j += 1
        yield i, j
        i = j


def sources(
    row: list[str], rule: Rule, common: set[str]
) -> Iterator[tuple[Shift, int, bool]]:
    """Yield a phrase, its start, and whether the intervening Mass is the learned one."""
    for i, j in spans(row):
        if j - i > 3 or (j - i == 1 and row[i].casefold() in common):
            continue
        for forward in (True, False):
            if forward:
                if i < 3 or row[i - 3] != rule.p:
                    continue
                x, mid, start = row[i - 2], row[i - 1], i - 3
            else:
                if j + 1 >= len(row):
                    continue
                x, mid, start = row[j + 1], row[j], i
            if not eligible_x(x, common):
                continue
            exact = mid == (rule.m if forward else rule.n)
            if exact or mid.casefold() in common:
                yield Shift(x, tuple(row[i:j]), forward), start, exact


def candidates(path: Path, rule: Rule, common: set[str]) -> dict[Shift, bool]:
    """Any observation with the learned middle Mass takes priority over controls."""
    result: dict[Shift, bool] = {}
    for row in rows(path):
        for shift, _, direct in sources(row, rule, common):
            result[shift] = direct or result.get(shift, False)
    return result


def attest(path: Path, wanted: set[Words], rule: Rule) -> set[Words]:
    """Exact substring checks, including prefixes of longer capitalized runs."""
    seen: set[Words] = set()
    middle = {rule.m, rule.n}
    for row in rows(path):
        for i, mass in enumerate(row):
            if mass not in middle:
                continue
            lead = int(mass == rule.m)
            for width in (1, 2, 3):
                for left in (1, width) if width > 1 else (1,):
                    start = i - left - lead
                    stop = i + 2 + width - left
                    if start < 0 or stop > len(row):
                        continue
                    phrase = tuple(row[start:stop])
                    if phrase in wanted:
                        seen.add(phrase)
    return seen


def variants(path: Path, wanted: set[Words]) -> tuple[set[Words], set[Words]]:
    """Check target variants including case changes and truncated phrases."""
    widths: dict[str, set[int]] = defaultdict(set)
    targets = {tuple(w.casefold() for w in phrase) for phrase in wanted}
    for phrase in targets:
        widths[phrase[0]].add(len(phrase))
    exact: set[Words] = set()
    folded: set[Words] = set()
    for row in rows(path):
        lower = [word.casefold() for word in row]
        for i, word in enumerate(lower):
            if word not in widths:
                continue
            for size in widths[word]:
                candidate = tuple(lower[i : i + size])
                if candidate in targets:
                    folded.add(candidate)
                    exact.add(tuple(row[i : i + size]))
    return exact & wanted, folded


def check_novelty(rule: Rule, hits: list[Shift]) -> None:
    """Count successful edits with an earlier case variant or shorter form."""
    forward = {s.alternatives(rule)[0] for s in hits if s.forward}
    backward = {s.alternatives(rule)[0] for s in hits if not s.forward}
    short = {phrase[1:] for phrase in backward}
    exact: set[Words] = set()
    folded: set[Words] = set()
    for path in SPLITS[:2]:
        same, lower = variants(path, forward | backward | short)
        exact.update(same)
        folded.update(lower)
    for label, group in [
        ("Forward", forward),
        ("Backward", backward),
        ("Without outer", short),
    ]:
        count = sum(tuple(w.casefold() for w in phrase) in folded for phrase in group)
        print(
            label, len(group), "earlier exact", len(group & exact), "case folded", count
        )


def fresh(rule: Rule, common: set[str]) -> dict[Shift, bool]:
    """Exclude pairs with any proposed output already observed in A or B."""
    first, second, _ = SPLITS
    choices = candidates(second, rule, common)
    print(
        "Source and control pairs",
        Counter((s.forward, v) for s, v in choices.items()),
        flush=True,
    )
    wanted = {phrase for s in choices for phrase in s.alternatives(rule)}
    wanted.update(s.original(rule) for s, v in choices.items() if not v)
    prior = attest(first, wanted, rule)
    here = attest(second, wanted, rule)
    prior.update(here)
    return {
        s: v
        for s, v in choices.items()
        if (v or s.original(rule) not in here)
        and not any(phrase in prior for phrase in s.alternatives(rule))
    }


@dataclass(slots=True)
class Exposure:
    """Count individual and simultaneous paragraph membership."""

    left: Counter[str] = field(default_factory=Counter)
    right: Counter[Words] = field(default_factory=Counter)
    both: Counter[tuple[str, Words]] = field(default_factory=Counter)
    x_roles: set[tuple[str, bool]] = field(default_factory=set)
    y_roles: set[tuple[Words, bool]] = field(default_factory=set)

    def band(self, s: Shift) -> Band:
        """Match counts in groups 1, 2-3, 4-7, ..."""
        return (
            self.left[s.x].bit_length(),
            self.right[s.y].bit_length(),
            self.both[(s.x, s.y)].bit_length(),
        )

    def roles(self, s: Shift) -> bool:
        """Check that each endpoint occupied its new role with some partner."""
        return (s.x, not s.forward) in self.x_roles and (
            s.y,
            not s.forward,
        ) in self.y_roles


def exposure(
    path: Path,
    choices: dict[Shift, bool],
    rule: Rule,
    common: set[str],
    *,
    roles: bool = False,
) -> Exposure:
    """Find pairs sharing a paragraph anywhere, ignoring distances and order."""
    xs = {s.x for s in choices}
    partners: dict[Words, set[str]] = defaultdict(set)
    for shift in choices:
        partners[shift.y].add(shift.x)
    out = Exposure()
    for row in rows(path):
        left = xs.intersection(row)
        right = {
            tuple(row[i : i + w])
            for start, end in spans(row)
            for i in range(start, end)
            for w in range(1, min(3, end - i) + 1)
        }
        right = {q for q in right if q in partners}
        out.left.update(left)
        out.right.update(right)
        for y in right:
            for x in partners[y].intersection(left):
                out.both[(x, y)] += 1
        if roles:
            for shift, _, exact in sources(row, rule, common):
                if exact:
                    out.x_roles.add((shift.x, shift.forward))
                    out.y_roles.add((shift.y, shift.forward))
    return out


def show(label: str, group: list[Shift], seen: set[Words], rule: Rule) -> None:
    """Report distinct proposals witnessed in C, including order and Mass controls."""
    hits = [0, 0, 0]
    partial = 0
    multi = 0
    for item in group:
        for i, phrase in enumerate(item.alternatives(rule)):
            hits[i] += phrase in seen
        if len(item.y) > 1:
            multi += 1
            partial += item.one(rule) in seen
    print(label, len(group), hits, "partial", partial, "of", multi)


def compare[K: Hashable](
    label: str,
    direct: list[Shift],
    others: list[Shift],
    key: Callable[[Shift], K],
    confirmed: set[Shift],
) -> None:
    """Compare alternatives within matched groups."""
    totals: Counter[K] = Counter()
    hits: Counter[K] = Counter()
    for s in others:
        band = key(s)
        totals[band] += 1
        hits[band] += s in confirmed
    matched = [s for s in direct if key(s) in totals]
    expected = sum(hits[key(s)] / totals[key(s)] for s in matched)
    print(
        label,
        len(others),
        "matches",
        len(matched),
        "actual",
        sum(s in confirmed for s in matched),
        "expected",
        round(expected, 2),
    )


def run(rule: Rule, common: set[str]) -> None:
    """Compare the recombinations under the same novelty condition."""
    choices = fresh(rule, common)
    print("Novel", Counter((s.forward, v) for s, v in choices.items()), flush=True)
    first, second, third = SPLITS
    wanted = {phrase for s in choices for phrase in s.alternatives(rule)}
    wanted.update(s.one(rule) for s, v in choices.items() if v)
    seen = attest(third, wanted, rule)
    del wanted
    a = exposure(
        first, {s: v for s, v in choices.items() if v}, rule, common, roles=True
    )
    b = exposure(second, choices, rule, common)
    with (SCRATCH / "predictions.tsv").open("w", encoding="utf-8") as output:
        print(rule.m, rule.n, rule.p, sep="\t", file=output)
        for s, v in choices.items():
            if v:
                flags = "".join(
                    str(int(phrase in seen)) for phrase in s.alternatives(rule)
                )
                print(
                    s.x,
                    " ".join(s.y),
                    int(s.forward),
                    a.both[(s.x, s.y)],
                    int(a.roles(s)),
                    flags,
                    int(s.one(rule) in seen),
                    sep="\t",
                    file=output,
                )
    # The stricter comparison disallows punctuation-only midpoints.
    word_controls: set[Shift] = set()
    for row in rows(second):
        for shift, at, exact in sources(row, rule, common):
            if not exact and shift in choices and not choices[shift]:
                mid = row[at + (2 if shift.forward else len(shift.y))]
                if any(c.isalpha() for c in mid):
                    word_controls.add(shift)
    confirmed = {s for s in choices if s.alternatives(rule)[0] in seen}
    for forward in (True, False):
        direct = [s for s, v in choices.items() if v and s.forward == forward]
        others = [s for s, v in choices.items() if not v and s.forward == forward]
        print("Forward", forward)
        show("All", direct, seen, rule)
        show("No contact", [s for s in direct if not a.both[(s.x, s.y)]], seen, rule)
        show("One", [s for s in direct if len(s.y) == 1], seen, rule)
        show("Multiple", [s for s in direct if len(s.y) > 1], seen, rule)
        show("Roles", [s for s in direct if a.roles(s)], seen, rule)
        compare("Alternative midpoint", direct, others, b.band, confirmed)
        compare(
            "Same X, width, alphabetic content",
            direct,
            [s for s in others if s in word_controls],
            lambda s: (s.x, len(s.y), b.band(s)),
            confirmed,
        )
        compare(
            "Both roles vs fewer",
            [s for s in direct if a.roles(s)],
            [s for s in direct if not a.roles(s)],
            lambda s: (len(s.y), a.band(s), b.band(s)),
            confirmed,
        )
    check_novelty(
        rule, [s for s, direct_hit in choices.items() if direct_hit and s in confirmed]
    )


def rewrite(
    prompt: str, rule: Rule, common: set[str], table: Evidence
) -> Iterator[str]:
    """Apply each possible edit independently, leaving the rest unchanged."""
    row = prompt.split()
    for item, at, exact in sources(row, rule, common):
        if exact:
            end = at + len(item.original(rule))
            partial = (
                not item.forward
                and len(item.y) == 2
                and table.choices(item.y[0])["switch"]
            )
            proposal = item.one(rule) if partial else item.alternatives(rule)[0]
            yield " ".join((*row[:at], *proposal, *row[end:]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--rewrite",
        nargs="+",
        help="Apply the saved rule to each space-separated text.",
    )
    args = parser.parse_args()
    if args.rewrite:
        main_rule, main_common = read()
        positions = evidence(main_rule)
        for text in args.rewrite:
            print(
                text,
                "→",
                " | ".join(rewrite(text, main_rule, main_common, positions))
                or "[no match]",
            )
    else:
        split()
        run(*learn())
