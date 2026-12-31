"""Reconstruct the gap controls and the exchanges between matched articles."""

from __future__ import annotations

import csv
from collections import Counter
from dataclasses import dataclass, field
from fractions import Fraction
from functools import partial
from itertools import batched, groupby, product
from math import lcm, sqrt
from pathlib import Path
from statistics import mean, variance
from typing import TYPE_CHECKING

from ai.training.simple.reading.verify import projected, replay

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

    from ai.training.simple.reading.verify.projected import Question
    from ai.training.simple.reading.verify.replay import Example, Window

PUBLISHED = Path(__file__).resolve().parents[1] / "results"
LEDGERS = replay.ROOT / "reading" / "gaps"
TOPIC = {"olympic", "olympics", "olympian", "olympians"}
MAIN = "literal_extension"
GAP_RULES = ("slots_relative", "counts_relative")
EXCHANGES = ("A", MAIN, "swapped", "mirror", "anywhere", "occupancy", *GAP_RULES)
DIAGNOSTICS = (MAIN, "counts_relative", "slots_relative", "occupancy")
type Tally = Counter[tuple[int, int]]
type Function = Callable[[projected.Question], tuple[Fraction, ...]]
type Ledger = dict[tuple[int, int, str, str], tuple[int, ...]]
type Row = tuple[str | int, ...]


def marked(article: Example) -> bool:
    """Test topic membership before removing any overlaps."""
    return any(x in TOPIC for w in article.windows for _, x in w or ())


def jointly_mask(article: Example, peer: Example) -> Question:
    """Screen each edition against the opposite edition of both raw pages."""
    q = projected.suppress(article)
    a, b, c, d = peer.windows
    if b is None:
        raise ValueError("The other article lacks a second target")

    def exclude(row: Window, opposite: Window) -> Window:
        forbidden = {x for _, x in opposite}
        return tuple((i, x) for i, x in row if x not in forbidden)

    u, v = q.rows
    w, z = q.columns
    rows = exclude(u, c + d), exclude(v, c + d)
    columns = exclude(w, a + b), exclude(z, a + b)
    lost = sum(map(len, q.rows + q.columns)) - sum(map(len, rows + columns))
    return projected.Question(q.row, rows, columns, q.removed + lost)


@dataclass
class Case:
    """Represent a single query or two disjoint articles as one observation."""

    pages: tuple[Question, ...]
    orientation: int
    topic: bool
    scores: dict[tuple[str, str, str], int] = field(default_factory=dict)
    positive: int = -1

    @property
    def nonempty(self) -> int:
        """Count all surviving windows."""
        return sum(bool(w) for page in self.pages for w in page.rows + page.columns)

    def groups(self) -> set[str]:
        """Reconstruct reporting categories before consulting the summaries."""
        labels = {"all", "olympic" if self.topic else "other"}
        if len(self.pages) == 2:
            labels.add("reversed" if self.orientation else "ordinary_order")
            size = "eight"
        else:
            if self.pages[0].removed == 0:
                labels.add("no_removal")
            size = "four"
        if self.nonempty == 4 * len(self.pages):
            labels.add(size)
            if not self.topic:
                labels.add(f"other_{size}")
        return labels

    def compare(self, rule: str, score: Function, ledger: Ledger) -> None:
        """Keep one common denominator over both real and both exchanged accounts."""
        support: list[Fraction] = []
        margin: list[Fraction] = []
        for x, y in product(self.pages, repeat=2):
            a, b, c, d = score(x._replace(columns=y.columns))
            same, opposite = (a + d, b + c) if not self.orientation else (b + c, a + d)
            support.append(same)
            margin.append(same - opposite)
        if len(self.pages) == 1:
            self.scores[("role", "sum", rule)] = sign(margin[0])
            return
        self.record("support", rule, support, ledger)
        self.record("margin", rule, margin, ledger)

    def record(
        self, key: str, rule: str, scores: list[Fraction], ledger: Ledger
    ) -> None:
        """Check one complete article exchange before counting the outcome."""
        x, y = self.pages
        scale = lcm(*(v.denominator for v in scores))
        matrix = tuple(int(v * scale) for v in scores)
        item = (x.row, y.row, key, rule)
        expected = (self.orientation, int(self.topic), self.nonempty, *matrix)
        actual = ledger.pop(item)
        if expected != actual:
            raise ValueError(f"Differing partner scores {item} {expected} vs {actual}")
        if key == "support" and rule == MAIN:
            if min(matrix) < 0:
                raise ValueError("Negative support in the main comparison")
            self.positive = sum(v > 0 for v in matrix)
        a0, b0, c0, d0 = matrix
        decision = replay.mutual((a0, b0, c0, d0))
        self.scores[(key, "strict", rule)] = 0 if decision < 0 else 1 - 2 * decision
        self.scores[(key, "sum", rule)] = sign(a0 + d0 - b0 - c0)


def sign(n: Fraction | int) -> int:
    """Include ties in all summaries."""
    return (n > 0) - (n < 0)


def cases(split: str) -> tuple[list[Case], list[Case]]:
    """Pair within the four strata, removing the odd article in each."""
    pages = list(replay.pairs(split))
    singles = [Case((projected.suppress(e),), e.answer, marked(e)) for e in pages]
    couples: list[Case] = []
    for case in singles:
        later = case.pages[0].columns[1]
        shortcut = int(any(x == "olympics" for _, x in later))
        case.scores[("role", "sum", "one_word")] = (
            1 if shortcut == case.orientation else -1
        )
    for (answer, topic), group in groupby(sorted(pages, key=stratum), key=stratum):
        ordered = sorted(
            group, key=lambda e: replay.order("partner", f"{split}.same.{e.row}")
        )
        for batch in batched(ordered, 2):
            if len(batch) == 2:
                x, y = batch
                masked = (jointly_mask(x, y), jointly_mask(y, x))
                simple = {w for q in masked for row in q.rows for _, w in row}
                ordinary = {w for q in masked for col in q.columns for _, w in col}
                if simple & ordinary:
                    raise ValueError(f"Shared words in {split} {x.row} {y.row}")
                couples.append(Case(masked, answer, topic))
    if len({q.row for c in couples for q in c.pages}) != 2 * len(couples):
        raise ValueError("Reused article")
    return singles, couples


def stratum(article: Example) -> tuple[int, bool]:
    """Match order and topic exactly."""
    return article.answer, marked(article)


def encode(w: Window, shape: str) -> int:
    """Pack surviving signed positions or the two directional counts."""
    if shape == "slots":
        return sum(1 << (i + 6) for i, _ in w)
    return sum(7 if i < 0 else 1 for i, _ in w)


def gap(
    q: Question, shape: str, mode: str, counts: tuple[Tally, Tally]
) -> tuple[Fraction, ...]:
    """Compare correct and crossed article frequencies using exact division."""
    result: list[Fraction] = []
    for x, y in product(q.rows, q.columns):
        k = (encode(x, shape), encode(y, shape))
        yes, no = counts[0][k], counts[1][k]
        if mode == "relative":
            result.append(Fraction(yes - no, yes + no or 1))
        else:
            result.append(
                Fraction(yes - no if mode == "difference" else sign(yes - no))
            )
    return tuple(result)


def symbols(q: Question, table: projected.Table, name: str) -> tuple[Fraction, ...]:
    """Apply the independent signed word comparison to a new pairing."""
    return tuple(map(Fraction, table.matrix(q, name)))


def methods(a: list[Example], b: list[Example]) -> Iterator[tuple[str, Function]]:
    """Build each alternative from the permitted training data alone."""
    for shape in ("slots", "counts"):
        tables: tuple[Tally, Tally] = (Counter(), Counter())
        for e in a:
            q = projected.suppress(e)
            rows = [encode(w, shape) for w in q.rows]
            columns = [encode(w, shape) for w in q.columns]
            for reversed_order in (0, 1):
                keys = set(zip(rows, columns, strict=True))
                tables[int(e.answer != reversed_order)].update(keys)
                columns.reverse()
        for variant in ("difference", "sign", "relative"):
            yield (
                f"{shape}_{variant}",
                partial(gap, shape=shape, mode=variant, counts=tables),
            )
    extra = [e._replace(answer=y) for e in b if (y := projected.literal(e)) >= 0]
    for name in ("A", MAIN, "occupancy", "anywhere"):
        table = projected.tally(a if name == "A" else a + extra, name)
        for mode in (name, "swapped", "mirror") if name == MAIN else (name,):
            yield mode, partial(symbols, table=table, name=mode)
        del table


def read_ledger(split: str) -> Ledger:
    """Reject repeated keys even when their scores coincide."""
    data: Ledger = {}
    with (LEDGERS / f"{split}.tsv").open(encoding="ascii") as raw:
        rows = csv.reader(raw, delimiter="\t")
        if next(rows) != [
            "left",
            "right",
            "reversed",
            "olympic",
            "nonempty",
            "measure",
            "rule",
            "a",
            "b",
            "c",
            "d",
        ]:
            raise ValueError("Partner ledger fields changed")
        for x, y, orientation, topic, seen, measure, rule, *rest in rows:
            key = int(x), int(y), measure, rule
            if key in data:
                raise ValueError(f"Duplicate exchange {key}")
            data[key] = tuple(map(int, (orientation, topic, seen, *rest)))
    return data


def stats(grades: list[int]) -> Row:
    """Keep every observation and give half credit for ties."""
    percent = f"{(1 + mean(grades)) / 2:.6f}" if grades else "-"
    return grades.count(1), grades.count(0), grades.count(-1), percent


def rate_fields(items: list[Case], grades: list[int]) -> Row:
    """Recover the orientation weights from the selected article rows."""
    base = (len(items), *stats(grades))
    if len(items[0].pages) == 2:
        return base
    first, later = (
        [g for e, g in zip(items, grades, strict=True) if e.orientation == direction]
        for direction in (0, 1)
    )
    equal = f"{0.5 + (mean(first) + mean(later)) / 4:.6f}" if first and later else "-"
    return *base, *stats(first), *stats(later), equal


def paired_fields(items: list[Case], before: list[int], after: list[int]) -> Row:
    """Check all nine transitions and the standard error over independent units."""
    transitions = list(zip(before, after, strict=True))
    changes = [(v - u) / 2 for u, v in transitions]
    se = f"{sqrt(variance(changes) / len(items)):.6f}" if len(items) > 1 else "-"
    base = (
        len(items),
        *(transitions.count((x, y)) for x in (1, 0, -1) for y in (1, 0, -1)),
        f"{mean(changes):.6f}",
        se,
    )
    if len(items[0].pages) == 2:
        return base
    groups = [
        [g for e, g in zip(items, changes, strict=True) if e.orientation == direction]
        for direction in (0, 1)
    ]
    effect = f"{mean(map(mean, groups)):.6f}" if all(groups) else "-"
    balanced_se = (
        f"{sqrt(sum(variance(g) / len(g) for g in groups)) / 2:.6f}"
        if min(map(len, groups)) >= 2
        else "-"
    )
    return *base, effect, balanced_se


def check_report(path: Path, rows: list[Row]) -> None:
    """Reject missing, duplicated or unequal published summary rows."""
    expected = Counter("\t".join(map(str, row)) for row in rows)
    original = Counter(path.read_text(encoding="ascii").splitlines()[1:])
    if expected != original:
        raise ValueError(
            f"{path.name} {next(iter(expected - original), None)} vs {next(iter(original - expected), None)}"
        )
    print(path.name, len(rows), "identical")


def summarize(split: str, stem: str, cases: list[Case]) -> None:
    """Compare single-article rates and two-article exchange rates separately."""
    rates: list[Row] = []
    paired: list[Row] = []
    for group in {g for c in cases for g in c.groups()}:
        items = [c for c in cases if group in c.groups()]
        for key in items[0].scores:
            measure, mode, rule = key
            cross = measure != "role"
            prefix = (measure, group, mode) if cross else (mode, group)
            after = [e.scores[key] for e in items]
            rates.append((*prefix, rule, *rate_fields(items, after)))
            if rule != MAIN and (cross or rule != "A"):
                continue
            labels = (measure, group) if cross else (group,)
            controls = (
                ("A", "occupancy", "anywhere") if cross else ("occupancy", "one_word")
            )
            for control in (*controls, *GAP_RULES):
                before = [e.scores[(measure, mode, control)] for e in items]
                paired.append(
                    (
                        *labels,
                        control,
                        mode,
                        rule,
                        mode,
                        *paired_fields(items, before, after),
                    )
                )
    check_report(PUBLISHED / split / f"{stem}.tsv", rates)
    check_report(PUBLISHED / split / f"{stem}_changes.tsv", paired)


def exclusions(split: str, pairs: list[Case]) -> Iterator[Row]:
    """Count pairs that a single supported match could resolve by exclusion."""
    groups: dict[str, list[Case]] = {
        name: []
        for name in (
            "all",
            "eight",
            "incomplete",
            "any_empty_account",
            "empty_article",
            *(f"empty_accounts_{n}" for n in range(5)),
        )
    }
    for pair in pairs:
        if pair.positive < 0:
            raise ValueError("Missing primary support")
        groups["all"].append(pair)
        groups["eight" if pair.nonempty == 8 else "incomplete"].append(pair)
        empty = sum(not any(side) for q in pair.pages for side in (q.rows, q.columns))
        groups[f"empty_accounts_{empty}"].append(pair)
        if empty:
            groups["any_empty_account"].append(pair)
        if any(not any(q.rows + q.columns) for q in pair.pages):
            groups["empty_article"].append(pair)
    levels = {"all": 5, "eight": 2, "any_empty_account": 2}
    for group, items in groups.items():
        for cells in ("all", *range(levels.get(group, 0))):
            subset = (
                items if cells == "all" else [q for q in items if q.positive == cells]
            )
            outcomes: list[int] = []
            for rule in DIAGNOSTICS:
                values = [q.scores[("support", "sum", rule)] for q in subset]
                outcomes.extend(values.count(g) for g in (1, 0, -1))
            yield split, group, cells, len(subset), *outcomes


def run() -> None:
    """Compare all cross-article matrices and the published diagnostic totals."""
    replay.OUTPUT.mkdir(parents=True, exist_ok=True)
    samples = {split: cases(split) for split in projected.PARTS}
    ledgers = {split: read_ledger(split) for split in projected.PARTS}
    for name, score in methods(*replay.training()):
        for split, (individual, paired) in samples.items():
            if name not in {"swapped", "mirror", "anywhere"}:
                for item in individual:
                    item.compare(name, score, ledgers[split])
            if name in EXCHANGES:
                for item in paired:
                    item.compare(name, score, ledgers[split])
        del score
    for split, (individual, paired) in samples.items():
        if ledgers[split]:
            raise ValueError(f"Unmatched scores in {split}")
        print(
            split,
            len(individual),
            "articles",
            len(paired),
            "pairs",
            16 * len(paired),
            "matrices",
        )
        summarize(split, "gaps", individual)
        summarize(split, "partners", paired)
    with (replay.OUTPUT / "exclusions.tsv").open(
        "w", encoding="ascii", newline=""
    ) as dest:
        writer = csv.writer(dest, delimiter="\t", lineterminator="\n")
        labels = [
            f"{rule}_{field}"
            for rule in DIAGNOSTICS
            for field in ("win", "tie", "loss")
        ]
        writer.writerow(("split", "group", "positive_cells", "n", *labels))
        for split, (_, paired) in samples.items():
            writer.writerows(exclusions(split, paired))


if __name__ == "__main__":
    run()
