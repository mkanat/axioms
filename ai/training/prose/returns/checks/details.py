"""Rebuild parent counterfactuals and check every row of the detailed reports."""

from __future__ import annotations

import argparse
import csv
from bisect import bisect_right
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.returns.checks.direct import DECISION, FILL, RULES, Outcome, Pair
from ai.training.prose.returns.checks.preflight import BASES, mapped
from ai.training.prose.returns.checks.replay import RW

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.returns.checks.direct import Words

SHORT = ("one", "literal", "late", "chosen")
DETAIL = (*SHORT, "donor", "shift", "start", "adjacent")
WIDTH = 32
UNIT = 1 << WIDTH
MASK = UNIT - 1
METHOD = 8 * WIDTH
EXTRA = METHOD * len(DETAIL)
SIGN = tuple(1 << (i * WIDTH) for i in range(len(DETAIL)))


def padded(words: Words) -> Words:
    """Clip only after the complete exchange, marking all positions after End."""
    return (*words, *FILL)[:6]


def following(words: memoryview[int], origin: int, n: int = 6) -> Words:
    """Return up to the first End, excluding the matched word and End itself."""
    span = tuple(words[origin + 1 : origin + n + 1])
    return span[: span.index(0)] if 0 in span else span


def controls(p: Pair, prefix: Words, source: Words) -> tuple[Words, ...]:
    """Independently splice out Y, then rotate the real neighbor around X."""
    before = source[: p.h]
    after = source[p.h + p.v :]
    x = prefix[p.x : p.x + p.w]
    if len(source) < p.h + p.v or p.x + p.w >= len(prefix):
        raise ValueError(("Misplaced transfer", p))
    selected = padded(before + x + after)
    shifted = padded(before + prefix[p.x + 1 : p.x + 1 + p.w] + after)
    start = padded(before + prefix[: p.w] + after)
    moved: Words = ()
    if before:
        moved = padded(before[:-1] + x + before[-1:] + after)
    elif after:
        moved = padded(after[:1] + x + after[1:])
    return selected, padded(source), shifted, start, moved


class Cut(NamedTuple):
    """One emitted answer and the observed remaining text."""

    result: Outcome
    row: int
    page: int
    start: int
    stop: int
    n: int
    truth: Words
    clear: bool
    new: bool
    first_page: bool
    first_return: bool


def performance(answer: Words, c: Cut) -> int:
    """Use one 32-bit integer per count so group totals can be added at once."""
    truth = c.truth
    first = truth[0] == answer[0]
    two = c.n >= 2 and truth[:2] == answer[:2]
    three = c.n >= 3 and truth[:3] == answer[:3]
    full = answer == truth
    changed = c.n >= 6 and answer != c.result.chosen
    return (
        first
        | (two << 32)
        | (three << 64)
        | ((full and c.n >= 6) << 96)
        | (full << 128)
        | (changed << 160)
        | ((changed and c.result.chosen == truth) << 192)
        | ((changed and full) << 224)
    )


def packet(c: Cut, answers: tuple[Words, ...]) -> int:
    """Pack counts for every method, available length and first-symbol differences."""
    if answers[3] != c.result.chosen:
        raise ValueError(("Different exchange", c.result.pair))
    first = answers[0][0]
    second = c.result.chosen[0]
    change = first != second
    extra = (
        1
        | ((c.n >= 2) << 32)
        | ((c.n >= 3) << 64)
        | ((c.n >= 6) << 96)
        | (change << 128)
        | ((change and second == c.truth[0]) << 160)
        | ((change and first == c.truth[0]) << 192)
    )
    packed = extra << EXTRA
    for j, a in enumerate(answers):
        packed |= performance(a, c) << (j * METHOD)
    return packed


def fields(total: int, count: int) -> Words:
    """Extract consecutive unsigned fields."""
    return tuple((total >> (k * WIDTH)) & MASK for k in range(count))


@dataclass
class Group:
    """Compute article signs directly from the two counts of correct sixes."""

    pages: int = 0
    rows: int = 0
    page: int = -1
    row: int = -1
    total: int = 0
    prior: int = 0
    up: int = 0
    down: int = 0

    def finish(self) -> None:
        """Count the direction on all methods in the preceding page."""
        page = self.total - self.prior
        self.prior = self.total
        actual = (page >> (3 * METHOD + 96)) & MASK
        for j, weight in enumerate(SIGN):
            other = (page >> (j * METHOD + 96)) & MASK
            if actual > other:
                self.up += weight
            elif actual < other:
                self.down += weight

    def add(self, c: Cut, counts: int) -> None:
        """Accumulate all counters together for one group."""
        if c.page != self.page:
            self.finish()
            self.pages += 1
            self.page = c.page
        if c.row != self.row:
            self.rows += 1
            self.row = c.row
        self.total += counts

    def report(self, method: str) -> Words:
        """Return the complete row expected in the parent details table."""
        k = DETAIL.index(method)
        return (
            self.pages,
            *fields(self.total >> EXTRA, 4),
            *fields(self.total >> (k * METHOD), 8),
            (self.up >> (k * WIDTH)) & MASK,
            (self.down >> (k * WIDTH)) & MASK,
        )


class Source:
    """Read training and observed text independently of the parent scorer."""

    def __init__(self, base: Path, split: str) -> None:
        """Use One as the literal fallback for both sources of training votes."""
        folder = base / "prose"
        target = folder / split
        self.training = mapped(base / "links" / "index" / "text", sequential=False)
        self.original = mapped(folder / "literal" / f"{split}.one")
        self.width = self.original[::8]
        if len(self.width) >= UNIT:
            raise ValueError("At most 2^32-1 observations fit the packed counts")
        self.words = mapped(target / "text")
        self.starts = mapped(target / "starts")
        self.pages = mapped(target / "pages")
        self.letters = (target / "letters").read_bytes()
        self.known = (base / "links" / "index" / "counts").stat().st_size // 4 - 1
        self.overlap = mapped(folder / "overlap" / f"{split}.rows")
        self.six = mapped(folder / "overlap" / f"{split}.six")
        self.report = folder / "returns"
        self.split = split
        self.numbers = [p - r - 2 for r, p in enumerate(self.starts)]
        self.first_long: dict[int, int] = {}

    def cuts(self, table: memoryview[int]) -> Iterator[Cut]:
        """Recover the first switch per article and first prediction per target position."""
        page = -1
        previous = -1
        positions: set[int] = set()
        for k, flag in enumerate(table[9::RW]):
            if not flag & 1:
                continue
            data = DECISION.unpack_from(table, k * DECISION.size)
            p = Pair._make(data[:10])
            i = p.request
            if i <= previous:
                raise ValueError(("Out of order transfer", i, previous))
            previous = i
            r = bisect_right(self.numbers, i) - 1
            start = self.starts[r]
            stop = start + 1 + i - self.numbers[r]
            n = self.starts[r + 1] - stop - 1
            result = Outcome(
                p, data[10], data[11], data[12], data[13:19], data[19:25], data[25:31]
            )
            if self.pages[r] != page:
                positions.clear()
            yield Cut(
                result,
                r,
                self.pages[r],
                start,
                stop,
                n,
                padded(tuple(self.words[stop : stop + min(n, 6)])),
                not any(self.overlap[2 * r : 2 * r + 2]),
                self.six[i] == 0,
                self.pages[r] != page,
                stop + p.h not in positions,
            )
            positions.add(stop + p.h)
            page = self.pages[r]

    def broad(self, c: Cut) -> Iterator[str]:
        """Find all wide-report labels on this issued opening."""
        r = c.row
        i = c.result.pair.request
        yield "all"
        yield "first_row" if r == 0 or self.pages[r - 1] != c.page else "later_row"
        if self.letters[c.truth[0]]:
            yield "word"
        if c.new and all(self.letters[w] for w in c.truth):
            yield "new_words"
        if r not in self.first_long:
            end = self.numbers[r + 1]
            self.first_long[r] = next(
                (j for j in range(self.numbers[r], end) if self.width[j] >= 32), end
            )
        if i < self.first_long[r]:
            yield "no_prior_32"

    def classify(self, c: Cut, x: Words) -> Iterator[str]:
        """Classify exchange support and the locations relative to both paragraph ends."""
        d = c.result
        p = d.pair
        stop = p.h + p.w
        first = self.numbers[c.row]
        known = self.width[first + p.x + p.w - 1] >= p.w
        if known:
            yield "familiar_x"
        elif max(x) >= self.known:
            yield "new_mass"
        else:
            yield "new_x"
        yield "one_vote" if d.votes == 1 else "multiple"
        yield "tied" if d.flags & 2 else "unique"
        yield "ambiguous" if d.flags & 4 else "unopposed"
        yield "immediate" if p.h == 0 else "later"
        yield "opening" if p.x == 0 else "inside"
        yield "word" if p.w == 1 else "collection"
        yield "equal" if p.w == p.v else "unequal"
        yield "fits" if stop <= 6 else "part"
        yield ("neither", "left_only", "right_only", "both")[p.flags & 3]
        if p.w > 1 and stop <= 6:
            yield "full_multi"
        if c.n >= 6:
            yield from self.complete(c, x, known=known)

    def complete(self, c: Cut, x: Words, *, known: bool) -> Iterator[str]:
        """Check splice edges only on author sixes that contain both positions."""
        p = c.result.pair
        end = p.h + p.w
        if all(c.result.chosen):
            yield "six_issued"
        if all(self.letters[w] for w in c.truth):
            yield "words"
        if c.truth[p.h : end] == x:
            yield "right_place"
        if end < 6 and self.letters[c.truth[end]]:
            yield "word_beyond"
        if end <= 6 and p.w > 1 and p.x and c.clear:
            yield "clear_multi_inside"
            if c.new and end < 6 and self.letters[c.truth[end]]:
                yield "new_clear_multi_inside_word_beyond"
        if c.new:
            if c.first_return:
                yield "new_first"
            if p.x:
                yield "new_inside"
            if not known:
                yield "new_with_new_x"
            if p.flags & 3 == 0:
                yield "new_neither"
            if end <= 6 and any(
                0 < j < 6 and self.width[p.request + j + 1] < 2 for j in (p.h, end)
            ):
                yield "new_join"

    def answers(self, c: Cut, *, columns: bool) -> tuple[Words, ...]:
        """Recreate each answer at the visible cut without borrowing selected output words."""
        d = c.result
        p = d.pair
        prefix = tuple(self.words[c.start : c.stop])
        one = padded(
            following(
                self.training, self.original[p.request * 8 + (5 if columns else 3)]
            )
        )
        donor = following(self.training, p.origin, 10)
        earlier = tuple(self.training[p.y : p.y + p.v])
        if earlier != donor[p.h : p.h + p.v] or earlier == prefix[p.x : p.x + p.w]:
            raise ValueError(("Invalid marked return", p))
        ctrl = controls(p, prefix, donor)
        return (one, d.literal, d.late, *ctrl)

    def verify(self, kind: str, rule: str) -> int:
        """Compare emitted replies and every detailed field with the independent tally."""
        stem = f"{self.split}.{kind}.{rule}"
        name = {"one.all": "primary", "one.all_columns": "columns"}.get(
            f"{kind}.{rule}", f"{kind}.{rule}.marked"
        )
        path = self.report / f"{self.split}.{name}"
        complete = rule in {"all", "all_columns"}
        columns = rule in {"columns", "all_columns"}
        detail: dict[str, Group] = defaultdict(Group)
        broad: dict[str, Group] = defaultdict(Group)
        issued = mapped(path)
        at = 0
        for c in self.cuts(mapped(self.report / stem)):
            p = c.result.pair
            if tuple(issued[at : at + 7]) != (p.request, *c.result.chosen):
                raise ValueError(("Unexpected issued reply", p))
            at += 7
            answers = self.answers(c, columns=columns)
            tally = packet(
                c,
                (*answers[:-1], answers[-1] or answers[3]) if complete else answers[:4],
            )
            for label in labels(c, answers, complete=complete):
                detail[label].add(c, tally)
            if complete:
                for label in self.broad(c):
                    broad[label].add(c, tally)
                x = tuple(self.words[c.start + p.x : c.start + p.x + p.w])
                for label in self.classify(c, x):
                    detail[label].add(c, tally)
        if at != len(issued):
            raise ValueError("Extra marked replies")
        for group in (*detail.values(), *broad.values()):
            group.finish()
        compare_rules(self.report / f"{self.split}.{kind}.rules.tsv", rule, detail)
        if complete:
            compare_reports(path, detail, broad)
        return at // 7


def labels(c: Cut, answers: tuple[Words, ...], *, complete: bool) -> Iterator[str]:
    """Apply first-marked and paragraph screens before checking for changed writing."""
    yield "issued"
    if c.first_page:
        yield "first_page"
    if c.clear:
        yield "clear"
    if c.new:
        yield "new"
    if complete:
        if c.new and c.clear:
            yield "new_clear"
        if c.first_return:
            yield "first_return"
        if answers[0] != answers[3]:
            yield "changed"
        if answers[3] == answers[4]:
            yield "unchanged_donor"
        if answers[-1]:
            yield "movable"
            if answers[-1] != answers[3]:
                yield "moved_placement"


def compare_rules(path: Path, rule: str, detail: dict[str, Group]) -> None:
    """Check the four reported methods for all seven eligibility rules."""
    keys = {"issued", "first_page", "clear", "new"}
    expected = {
        (k, m): d.report(m) for k, d in detail.items() if k in keys for m in SHORT
    }
    with path.open(encoding="utf-8") as src:
        readers = csv.reader(src, delimiter="\t")
        next(readers)
        for name, g, m, *values in readers:
            if name == rule and tuple(map(int, values)) != expected.pop((g, m)):
                raise ValueError(("Different rule counts", rule, g, m))
    if expected:
        raise ValueError(("Missing rule counts", rule, expected))


def compare_reports(
    path: Path, detail: dict[str, Group], broad: dict[str, Group]
) -> None:
    """Check full details and all paired changes in the wider fallback report."""
    expected = {(k, m): d.report(m) for k, d in detail.items() for m in DETAIL}
    with Path(str(path) + ".details.tsv").open(encoding="utf-8") as src:
        records = csv.reader(src, delimiter="\t")
        next(records)
        for g, m, *values in records:
            required = expected.pop((g, m))
            if tuple(map(int, values)) != required:
                raise ValueError(("Different detail", g, m, values, required))
    if expected:
        raise ValueError(("Missing details", expected))
    aliases = {"issued_clear": "clear", "issued_new": "new", "clear_new": "new_clear"}
    required_groups = set(broad) | (
        {"issued", "clear", "new", "first_page", "changed"} & detail.keys()
    )
    required_groups.update(k for k, v in aliases.items() if v in detail)
    with Path(str(path) + ".broad.tsv").open(encoding="utf-8") as src:
        records = csv.reader(src, delimiter="\t")
        next(records)
        for g, *values in records:
            required_groups.discard(g)
            name = aliases.get(g, g)
            # The detail label 'word' refers to X's width, the broad one to the author.
            group = (broad if name == "word" else detail).get(
                name, broad.get(name, Group())
            )
            verify_broad(g, tuple(map(int, values)), group)
    if required_groups:
        raise ValueError(("Missing paired report groups", required_groups))


def verify_broad(name: str, record: Words, group: Group) -> None:
    """Unissued replies cannot change a paired result."""
    a = group.report("one")
    b = group.report("chosen")
    if name in {"issued", "first_page", "changed", "issued_clear", "issued_new"}:
        if record[:16] != (a[0], group.rows, *a[1:10], *b[5:10]):
            raise ValueError(("Different issued totals", name, record, a, b))
    elif any(record[i + 5] - record[i] != b[i - 1] - a[i - 1] for i in range(6, 11)):
        raise ValueError(("Different broad net", name, record, a, b))
    if record[16:] != (*fields(group.total >> (EXTRA + 4 * WIDTH), 3), *a[10:]):
        raise ValueError(("Different broad comparison", name, record, a, b))


def run(data: str, split: str, kind: str) -> None:
    """Replay all decisions and all reported controls for one source of witnesses."""
    source = Source(BASES[data], split)
    for rule in RULES:
        count = source.verify(kind, rule)
        print(data, split, kind, rule, count, "marked replies verified", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", choices=BASES.keys())
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    parser.add_argument("--kind", choices=["one", "three"], required=True)
    args = parser.parse_args()
    run(args.data, args.split, args.kind)
