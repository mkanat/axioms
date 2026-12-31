# ruff: file-ignore[pytest-unittest-assertion]
"""Independently replay both correspondence searches on every possible small pairing."""

from __future__ import annotations

import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.simple.align import (
    addition,
    compare,
    exchange,
    ledger,
    prepare,
    rivals,
    unrestricted,
)
from ai.training.simple.align.test_align import data

if TYPE_CHECKING:
    from collections.abc import Iterator

type Mapping = dict[int, int]
type Pile = list[rivals.Mass]
type Counts = tuple[Counter[int], Counter[int]]
type Sites = set[tuple[int, int, int]]


def fixture(root: Path, work: Path) -> Path:
    """Include repetitions, alternate distances, reversed order and a numerical trap."""
    a = ["city", "player", "shop", "harbor"]
    b = ["town", "runner", "market", "port"]
    for lang, x, y in (("en", a, b), ("simple", b, a)):
        rows = []
        for i in range(4):
            next_word = x[(i + 1) % 4]
            repeated = y[(i + 2) % 4]
            rows.extend(
                [
                    f"{lang} labels alpha opening {x[i]} north {next_word}",
                    f"First four {lang} common north {x[i]} {x[i]} east",
                    f"Title words {x[i]} again {x[i]} north {next_word}",
                    f"{lang} mixed 99 numeral {x[i]} 82 {next_word}",
                    f"All of these accounts say {x[i]} . north {repeated}",
                ]
            )
        data(root, "train", lang, rows)
        data(root, "dev", lang, ["separate new title choice " + x[0] + " east"])
    return prepare.prepare("dev", root, work)


def maps(folder: Path) -> tuple[dict[str, Mapping], Sites]:
    """Give every trial its own mapping and one deliberately restricted training origin."""
    direct = [
        ("city", "town", 5),
        ("player", "runner", 7),
        ("shop", "market", 3),
        ("harbor", "port", 4),
    ]
    here = {
        "direct": direct,
        "twice": direct[1:],
        "supplied": direct[:2],
        "rotate": exchange.rotate(direct),
    }
    ids = {w: i for i, w in enumerate(exchange.words(folder))}
    table = {k: {ids[x]: ids[y] for x, y, _ in links} for k, links in here.items()}
    here["original"] = []
    exchange.maps(folder, here)
    path = folder / "maps"
    sites = {(x, ids["north"], -1) for x in table["direct"]}
    (path / "vocabulary").write_text(str(len(ids)), encoding="ascii")
    with (path / "support").open("w", encoding="ascii") as f:
        for item in sorted(sites):
            print(*item, file=f)
    return table, sites


def extras(a: rivals.Mass, b: rivals.Mass, table: Mapping, seen: Sites) -> Counter[str]:
    """Enumerate all position pairs relative to the two unique occupants."""
    out: Counter[str] = Counter()
    for x, y in table.items():
        if a.raw.count(x) != 1 or b.raw.count(y) != 1 or x in b.raw or y in a.raw:
            continue
        out["any"] += 1
        i = a.raw.index(x)
        j = b.raw.index(y)
        active: set[str] = set()
        for k, w in enumerate(a.raw):
            if not w or k == i or abs(i - k) > 3 or a.flags[k] & prepare.DIGIT:
                continue
            for h in b.at.get(w, []):
                if i - k == j - h:
                    active.add("signed")
                    if (x, w, i - k) in seen:
                        active.add("attested")
                if i - k == h - j:
                    active.add("opposite_side")
        out.update(active)
    return out


def direct(a: rivals.Mass, b: rivals.Mass, support: Counts, bonus: int) -> int:
    """Every shared origin in this fixture has fewer than 64 rows on either side."""
    common = a.origins & b.origins
    if not common and not bonus:
        return 0
    score = rivals.compare(a, b, support)
    n, _, d, total = score["places"]
    r = max((129 - support[0][w] - support[1][w] for w in common), default=0)
    return ((n + bonus) << 24) | (r << 16) | (d << 8) | total


def methods(
    a: rivals.Mass, b: rivals.Mass, table: dict[str, Mapping], seen: Sites
) -> dict[str, int]:
    """Keep the case where no earlier literal evidence exists separate."""
    bonuses = {k: extras(a, b, values, seen) for k, values in table.items()}
    result = {"original": 0}
    for rule, name in addition.RULES.items():
        if rule == "original":
            continue
        kind = rule if rule in {"any", "opposite_side", "attested"} else "signed"
        result[rule] = bonuses[name][kind]
    return result


def pile(folder: Path, language: str, mode: str, replacement: Mapping) -> Pile:
    """Translate only the still-visible words without changing their coordinates."""
    n = len(ledger.labels(folder / "key" / language))
    rows = unrestricted.active(folder, language, set(range(n)))
    result = []
    for row in rows.values():
        tape = rivals.project(row, hidden=mode == "hidden")
        words = tuple(
            (w // prepare.MASS) * prepare.MASS
            + replacement.get(w % prepare.MASS, w % prepare.MASS)
            for w in tape
        )
        result.append(rivals.Mass(words))
    return result


def frequencies(rows: Pile) -> Counter[int]:
    """Count one use per paragraph per origin."""
    return Counter(x for a in rows for x in a.origins)


def references(
    folder: Path, mode: str, lex: dict[str, Mapping], sites: Sites
) -> Iterator[tuple[Path, list[list[int]]]]:
    """Examine every alternative, ignoring the proposal data structure."""
    en = pile(folder, "en", mode, {})
    simple = pile(folder, "simple", mode, {})
    support = frequencies(en), frequencies(simple)
    extra = [[methods(a, b, lex, sites) for b in simple] for a in en]
    for rule in addition.RULES:
        choices = []
        for i, a in enumerate(en):
            row = []
            for j, b in enumerate(simple):
                bonus = extra[i][j][rule]
                if not a.origins & b.origins and rule not in {"expands", "permuted"}:
                    bonus = 0
                row.append(direct(a, b, support, bonus))
            choices.append(row)
        yield folder / "addition" / f"{mode}.{rule}", choices
    for rule, links in lex.items():
        shifted = pile(folder, "simple", mode, {v: k for k, v in links.items()})
        counts = frequencies(en), frequencies(shifted)
        yield (
            folder / "transfer" / f"{mode}.{rule}",
            [[direct(a, b, counts, 0) for b in shifted] for a in en],
        )


class Replay(unittest.TestCase):
    """Verify scores, tie counts and nominal addresses on every question."""

    def test_grid(self) -> None:
        """Check every possible unpaired comparison against a separate enumeration."""
        with TemporaryDirectory() as d:
            root = Path(d)
            work = root / "work"
            folder = fixture(root, work)
            table, sites = maps(folder)
            exchange.issue(
                folder,
                [folder / "maps"],
                prepare.compile_program("addition", work),
                "addition",
            )
            exchange.issue(
                folder,
                [folder / "maps" / k for k in table],
                prepare.compile_program("transfer", work),
            )
            for mode in ("visible", "hidden"):
                for stem, choices in references(folder, mode, table, sites):
                    for lang in prepare.LANGS:
                        rows = (
                            choices
                            if lang == "en"
                            else [list(row) for row in zip(*choices, strict=True)]
                        )
                        output = compare.little(Path(f"{stem}.{lang}"))
                        for i, values in enumerate(rows):
                            top = max(values)
                            expected = ledger.Decision(
                                top,
                                values.index(top) if top else ledger.MISSING,
                                values.count(top) if top else 0,
                            )
                            self.assertEqual(compare.result(output, i), expected)
