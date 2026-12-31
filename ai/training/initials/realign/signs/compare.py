"""Keep uppercase and lowercase omission evidence distinct in the same columns."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.initials.collect import sign
from ai.training.initials.inventory import BACK
from ai.training.initials.realign.grid import Grid, base, load
from ai.training.initials.realign.learn import HALVES, inputs
from ai.training.initials.realign.paths import TRAIN, WORK, Uses, markers
from ai.training.initials.realign.predict import side
from ai.training.initials.realign.transfer.build import DEST as TRANSFER
from ai.training.initials.realign.transfer.build import links

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.initials.collect import Words
    from ai.training.initials.realign.grid import Rows, Selection
    from ai.training.initials.realign.paths import Paths
    from ai.training.initials.realign.transfer.build import Keys, Votes


DEST = WORK / "signs"
TRANSLATIONS = {
    "merged": str.maketrans("S", "s"),
    "case": str.maketrans("Ss", "Ul"),
    "separate": str.maketrans("", ""),
    "lower": str.maketrans("S", "U"),
    "upper": str.maketrans("s", "l"),
}
MODES = tuple(TRANSLATIONS)
METHODS = (*MODES, "near", "of", "keep", "lower_keep", *("other_" + m for m in MODES))
HEADER = ("fold", "page", "row", "column", "short", "prior", "masks", *METHODS)


def combination(fold: str, short: str) -> tuple[str, str, str]:
    """Use one quarter, one half, and one label group in that half."""
    half = HALVES[int(fold) // 2]
    return fold, half, half + side(short)


def signs(prior: Words, skip: set[str]) -> str:
    """Mark a frequently skipped initial with its original case still visible."""
    out = []
    for w in prior[-BACK:]:
        kind = sign(w)
        if w in skip and kind != ".":
            kind = "S" if kind == "U" else "s"
        out.append(kind)
    return "".join(out).rjust(BACK, "_")


def merge(counts: Rows, method: str) -> Rows:
    """Aggregate the same observations after removing one or both case distinctions."""
    result: Rows = Counter()
    mapping = TRANSLATIONS[method]
    for (key, mask), n in counts.items():
        result[(key.translate(mapping), mask)] += n
    return result


class Group:
    """Use one designated source for both the marks and the columns."""

    def __init__(self, skip: set[str], cells: Rows) -> None:
        """Include both simple direct controls and all five position tables."""
        self.skip = skip
        self.lower = {w for w in skip if sign(w) == "l"}
        self.grids = {m: Grid(merge(cells, m)) for m in MODES}

    def assign(self, prior: Words, options: Paths) -> Selection:
        """Compare all legal readings at the same visible origin."""
        if len(options) == 1:
            return dict.fromkeys(MODES, options[0])
        key = signs(prior, self.skip)
        return {
            m: self.grids[m].decide(key.translate(table), options)
            for m, table in TRANSLATIONS.items()
        }

    def controls(self, prior: Words, options: Paths) -> Selection:
        """Compare the direct avoidance of particular marked words."""
        simple = base(prior, options, self.skip)
        result = {k: simple[k] for k in ("near", "of", "keep")}
        result["lower_keep"] = base(prior, options, self.lower)["keep"]
        return result


def prepare() -> dict[str, Group]:
    """Rebuild all sources and check reproduction of the earlier merged inventories."""
    total: dict[str, Uses] = defaultdict(Uses)
    for row in inputs():
        if len(row.options) == 1:
            for group in combination(row.group, row.short):
                total[group].add(row.prior, row.options[0])
    omitted = {k: t.markers() for k, t in total.items()}
    original = markers()
    cells: dict[str, Rows] = defaultdict(Counter)
    for row in inputs():
        if len(row.options) == 1:
            for group in combination(row.group, row.short):
                cells[group][(signs(row.prior, omitted[group]), row.options[0])] += 1
    for half in HALVES:
        if omitted[half] != original[half] or merge(cells[half], "merged") != load(
            half
        ):
            raise ValueError("Changed grouped source counts")
    for group in sorted(cells):
        print(
            group,
            cells[group].total(),
            len(omitted[group]),
            len(cells[group]),
            flush=True,
        )
    return {k: Group(omitted[k], table) for k, table in cells.items()}


def candidates() -> Iterator[tuple[str, str, str, str, str, str, str]]:
    """Revisit only the source observations stored before independent title checks."""
    with TRAIN.open(encoding="utf-8") as f:
        for line in f:
            group, page, row, col, p, s, ms = line.rstrip("\n").split("\t")
            yield group, page, row, col, s, p, ms


def openings(sources: dict[str, Group]) -> None:
    """Decide starts from the opposite article half, with and without label overlap."""
    with (DEST / "positions.tsv").open("w", encoding="utf-8") as output:
        output.write("\t".join(HEADER) + "\n")
        for fields in candidates():
            group, _, _, _, s, p, ms = fields
            if " " not in ms:
                continue
            options = tuple(ms.split())
            if len(set(map(len, options))) <= 1:
                continue
            prior = tuple(p.split())
            source = HALVES[1 - int(group) // 2]
            full = sources[source]
            other = sources[source + ("b" if side(s) == "a" else "a")]
            out = full.assign(prior, options)
            out.update(full.controls(prior, options))
            out.update(
                {"other_" + m: v for m, v in other.assign(prior, options).items()}
            )
            output.write("\t".join((*fields, *(out[k] for k in METHODS))) + "\n")


def earlier() -> dict[Keys, str]:
    """Read only the original source-side exclusion and projected names."""
    result = {}
    with (TRANSFER / "book.tsv").open(encoding="utf-8") as f:
        header = f.readline().split()
        i = header.index("cross")
        for line in f:
            parts = line.removesuffix("\n").split("\t")
            result[(parts[0], parts[1])] = parts[i]
    return result


def name(counts: Votes, i: int) -> str:
    """Return the leading exact name in one source or no extension."""
    if not counts:
        return ""
    winner = min(counts, key=lambda w: (-counts[w][i], w))
    return winner if counts[winner][i] else ""


def extensions(sources: dict[str, Group]) -> None:
    """Use an opposite quarter within the source half to assign the source names."""
    previous = earlier()
    books: dict[Keys, Votes] = defaultdict(dict)
    for fields in candidates():
        fold, _, _, _, s, p, ms = fields
        target = HALVES[int(fold) // 2], s
        if target not in previous:
            continue
        prior = tuple(p.split())
        positions = sources[str(int(fold) ^ 1)].assign(prior, tuple(ms.split()))
        proposed = links(prior, s, positions)
        names = books[target]
        for i, m in enumerate(MODES):
            v = proposed[m]
            if v:
                if v not in names:
                    names[v] = [0] * len(MODES)
                names[v][i] += 1
    with (DEST / "extensions.tsv").open("w", encoding="utf-8") as f:
        f.write("\t".join(("source", "short", *MODES)) + "\n")
        for key, old in sorted(previous.items()):
            columns = books.get(key, {})
            winners = tuple(name(columns, i) for i in range(len(MODES)))
            if winners[0] != old:
                raise ValueError("Changed unmodified extension")
            f.write("\t".join((*key, *winners)) + "\n")


if __name__ == "__main__":
    DEST.mkdir(parents=True, exist_ok=True)
    collections = prepare()
    openings(collections)
    extensions(collections)
