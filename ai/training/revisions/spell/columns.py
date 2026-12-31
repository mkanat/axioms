"""Rediscover the same changes in different Masses, then collect signed positions."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.spell.spelling import Rule, change, positions

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

    from ai.training.revisions.spell.spelling import Words


def rule_values(rule: Rule) -> tuple[int, int, int, int, str, str]:
    """Represent changes by token counts, two edge flags and literal characters."""
    return rule.old, rule.new, int(rule.start), int(rule.end), rule.gone, rule.made


def parse(items: list[str]) -> Rule:
    """Decode one row of the character-change table without trimming spaces."""
    w, v, begin, end, x, y = items
    return Rule(int(w), int(v), bool(int(begin)), bool(int(end)), x, y)


class Facts(NamedTuple):
    """Keep the separate counts at each distance, including their signs."""

    pages: int
    slots: list[Counter[str]]


class Seen(NamedTuple):
    """The same movement can be observed between several pairs of Masses."""

    rule: Rule
    offset: int
    x: str
    y: str
    pages: int
    letters: tuple[int, int, int, int]
    neighbors: tuple[int, int]
    reversed_neighbors: tuple[int, int]


def diverse(folder: Path) -> dict[Rule, Facts]:
    """Require three training pages and at least two distinct earlier Masses."""
    pages: Counter[Rule] = Counter()
    last: dict[Rule, str] = {}
    first: dict[Rule, str] = {}
    others: set[Rule] = set()
    with (folder / "intervals.tsv").open(encoding="utf-8") as src:
        for row in src:
            page, _, _, _, _, x, y, _ = row.rstrip("\n").split("\t")
            found = change(x, y)
            if not found:
                continue
            rule, _ = found
            if first.setdefault(rule, x) != x:
                others.add(rule)
            if last.get(rule) != page:
                pages[rule] += 1
                last[rule] = page
    return {
        r: Facts(n, [Counter() for _ in range(6)])
        for r, n in pages.items()
        if n >= 3 and r in others
    }


def readings(folder: Path) -> None:
    """Count supporting pages once per signed column and spelling."""
    facts = diverse(folder)
    prior = ""
    issued: set[tuple[Rule, int, str]] = set()
    with (folder / "intervals.tsv").open(encoding="utf-8") as src:
        for row in src:
            page, _, _, _, left, x, y, right = row.rstrip("\n").split("\t")
            found = change(x, y)
            if not found or found[0] not in facts:
                continue
            if page != prior:
                issued.clear()
                prior = page
            r, i = found
            for k, w in enumerate((*positions(x, i, r), left, right)):
                if w is None or (r, k, w) in issued:
                    continue
                issued.add((r, k, w))
                facts[r].slots[k][w] += 1
    with (
        (folder / "rules.tsv").open("w", encoding="utf-8") as out,
        (folder / "columns.tsv").open("w", encoding="utf-8") as columns,
    ):
        for number, (r, values) in enumerate(sorted(facts.items())):
            print(number, *rule_values(r), values.pages, sep="\t", file=out)
            for k, slot in enumerate(values.slots):
                for name, amount in sorted(slot.items()):
                    print(number, k, name, amount, sep="\t", file=columns)


class Catalog:
    """Align at the first differing letter and project into the available evidence."""

    def __init__(self, folder: Path | None) -> None:
        """Index by the earlier interval and the first character of the later one."""
        self.rows: dict[Rule, Facts] = {}
        self.keys: dict[tuple[int, bool, bool, str, str], list[Rule]] = defaultdict(
            list
        )
        if folder is None:
            return
        with (folder / "rules.tsv").open(encoding="utf-8") as src:
            for i, row in enumerate(src):
                index, *items, pages = row.rstrip("\n").split("\t")
                if int(index) != i:
                    raise ValueError("Invalid operation order")
                r = parse(items)
                self._add(r, Facts(int(pages), [Counter() for _ in range(6)]))
        lookup = list(self.rows)
        with (folder / "columns.tsv").open(encoding="utf-8") as src:
            for row in src:
                rule, k, mass, n = row.rstrip("\n").split("\t")
                self.rows[lookup[int(rule)]].slots[int(k)][mass] = int(n)

    def _add(self, r: Rule, facts: Facts) -> None:
        self.rows[r] = facts
        self.keys[(r.old, r.start, r.end, r.gone, r.made[:1])].append(r)

    def reverse_widths(self) -> Catalog:
        """Exchange old and new widths, keeping only witnessed joins and splits.

        Positions outside the changing interval are observed on both sides.
        Reversing it leaves the same four neighboring characters. The two
        nearest outside words agree by construction as well.
        """
        out = Catalog(None)
        for r, facts in self.rows.items():
            if r.old != r.new:
                backward = Rule(r.new, r.old, r.start, r.end, r.made, r.gone)
                out._add(backward, facts)
        return out

    def _eligible(self, x: str, partial: str, w: int) -> Iterable[Rule]:
        # Every possible change begins at the first differing position. A
        # deletion also fits if the next originally visible letter moves in.
        h = len(partial) - 1
        for stop in range(h, min(h + 4, len(x)) + 1):
            start = (w, h == 0, stop == len(x), x[h:stop])
            yield from self.keys.get((*start, partial[-1]), ())
            if stop > h and x[stop : stop + 1] == partial[-1]:
                yield from self.keys.get((*start, ""), ())

    def matches(self, old: Words, i: int, partial: str) -> list[Seen]:
        """Read neighboring words from the earlier version only."""
        out = []
        h = len(partial) - 1
        if (
            not partial
            or not old[i].startswith(partial[:-1])
            or old[i].startswith(partial)
        ):
            raise ValueError("Need the first visible discrepancy")
        for w in (1, 2):
            if i + w > len(old):
                continue
            x = " ".join(old[i : i + w])
            left = old[i - 1] if i else ""
            right = old[i + w] if i + w < len(old) else ""
            for r in self._eligible(x, partial, w):
                y = r.changes(x, h)
                if y is None or not y.startswith(partial):
                    continue
                p = positions(x, h, r)
                f = self.rows[r]
                c = f.slots
                letters = tuple(
                    c[k][v] if v is not None else 0 for k, v in enumerate(p)
                )
                words = (c[4][left], c[5][right])
                reversed_words = (c[4][right], c[5][left])
                out.append(
                    Seen(
                        r,
                        h,
                        x,
                        y,
                        f.pages,
                        (letters[0], letters[1], letters[2], letters[3]),
                        words,
                        reversed_words,
                    )
                )
        return out
