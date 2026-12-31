"""Read only source articles for the extension list in each direction."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.initials.collect import observed, sign
from ai.training.initials.controls import marked
from ai.training.initials.realign.grid import Grid, base
from ai.training.initials.realign.inverse import reverse, writable
from ai.training.initials.realign.learn import HALVES, inputs
from ai.training.initials.realign.paths import TRAIN, WORK, Uses, markers, portion

if TYPE_CHECKING:
    from ai.training.initials.collect import Words
    from ai.training.initials.realign.grid import Rows, Selection
    from ai.training.initials.realign.paths import Paths


DEST = WORK / "transfer"
READINGS = ("near", "cross", "keep", "of", "lower")
VOTES = (*READINGS, "page", "clip", "tail")
METHODS = (*VOTES, "rotate")
type Votes = dict[str, list[int]]
type Keys = tuple[str, str]


class Entry(NamedTuple):
    """Record the near support and every possible extension for the same opening."""

    count: int
    pages: int
    competitors: int
    names: Selection


type Book = dict[Keys, Entry]


class Reader:
    """Use only the designated source half, including derivation of all omission lists."""

    def __init__(self) -> None:
        """Partition unique alignments into quarter-specific observations."""
        by_part = [Uses() for _ in range(4)]
        for item in inputs():
            if len(item.options) == 1:
                by_part[int(item.group)].add(item.prior, item.options[0])
        self.skip = [view.markers() for view in by_part]
        profiles: list[Rows] = [Counter() for _ in range(4)]
        for item in inputs():
            if len(item.options) == 1:
                g = int(item.group)
                profiles[g][(marked(item.prior, self.skip[g]), item.options[0])] += 1
        self.table = [Grid(data) for data in profiles]
        self.half = markers()
        self.lower = {h: {w for w in self.half[h] if sign(w) == "l"} for h in HALVES}
        for i, profile in enumerate(profiles):
            print("unique", i, profile.total(), "omissions", len(self.skip[i]))

    def masks(self, prior: Words, options: Paths, part: int) -> Selection:
        """Use the opposite quarter in the same half for the cross assignment."""
        if len(options) == 1:
            return dict.fromkeys(READINGS, options[0])
        half = HALVES[part // 2]
        other = part ^ 1
        simple = base(prior, options, self.half[half])
        return {
            "near": options[0],
            "cross": self.table[other].decide(marked(prior, self.skip[other]), options),
            "keep": simple["keep"],
            "of": simple["of"],
            "lower": base(prior, options, self.lower[half])["keep"],
        }


def blocked(pages: Articles) -> set[Keys]:
    """Exclude any S with an earlier 2-10-token enclosed passage in the source."""
    return {
        (HALVES[portion(pages.by_row(row).page) // 2], s)
        for row, _, s, _ in reverse("train")
    }


def links(prior: Words, s: str, positions: Selection) -> Selection:
    """Keep the literal name between endpoints and the shorter comparison proposals."""
    out = {k: writable(" ".join(prior[-len(mask) :])) for k, mask in positions.items()}
    tail = writable(" ".join(prior[-len(s) :])) if len(prior) >= len(s) else ""
    out["tail"] = tail
    if out.get("near"):
        out["clip"] = tail
    return out


class Inventory:
    """Count each source occurrence once, separately tracking near pages."""

    def __init__(self) -> None:
        """Process pages in order, retaining only one small set of local identities."""
        self.counts: dict[Keys, Votes] = defaultdict(dict)
        self.page = ""
        self.seen: set[Keys] = set()

    def add(self, page: str, key: Keys, response: Selection) -> None:
        """Vote from exact strings. Page uses at most one count per (S,L) per page."""
        if page != self.page:
            self.page = page
            self.seen.clear()
        if response.get("near"):
            pair = key[1], response["near"]
            if pair not in self.seen:
                response["page"] = response["near"]
                self.seen.add(pair)
        cells = self.counts[key]
        for i, m in enumerate(VOTES):
            w = response.get(m)
            if w:
                if w not in cells:
                    cells[w] = [0] * len(VOTES)
                cells[w][i] += 1

    def book(self) -> Book:
        """Select leading expansions with lexical tie order and record their support."""
        result = {}
        for key, cells in self.counts.items():
            if not cells:
                continue
            chosen = {}
            for i, m in enumerate(VOTES):
                leader = min(cells, key=lambda text, j=i, c=cells: (-c[text][j], text))
                chosen[m] = leader if cells[leader][i] else ""
            counts = cells.get(chosen["near"], [0] * len(VOTES))
            alternatives = sum(row[0] > 0 for row in cells.values())
            result[key] = Entry(
                counts[0], counts[VOTES.index("page")], alternatives, chosen
            )
        return result


def rotate(book: Book) -> None:
    """Give each visible short spelling the next answer within its source group."""
    groups: dict[tuple[str, int, str], list[str]] = defaultdict(list)
    for (half, s), item in book.items():
        item.names["rotate"] = ""
        if item.names["near"]:
            groups[(half, len(s), s[0])].append(s)
    for (half, _, _), labels in groups.items():
        labels.sort()
        for s, other in zip(labels, [*labels[1:], labels[0]], strict=True):
            book[(half, s)].names["rotate"] = book[(half, other)].names["near"]


def train() -> Book:
    """Read all ( S ) rows in order and use all legal masks for the main methods."""
    reader = Reader()
    pages = Articles("train")
    ineligible = blocked(pages)
    print("ineligible source,short", len(ineligible), flush=True)
    counts = Inventory()
    with TRAIN.open(encoding="utf-8") as f:
        for r in observed():
            p = pages.by_row(r.row)
            group = portion(p.page)
            pair = HALVES[group // 2], r.word
            options: Paths = ()
            if r.mask:
                fields = next(f).split("\t")
                if fields[:6] != [
                    str(group),
                    p.page,
                    str(r.row),
                    str(r.column),
                    " ".join(r.prior),
                    r.word,
                ]:
                    raise ValueError("Inconsistent source record")
                options = tuple(fields[6].split())
            if pair in ineligible:
                continue
            selected = reader.masks(r.prior, options, group) if options else {}
            counts.add(p.page, pair, links(r.prior, r.word, selected))
        if f.readline():
            raise ValueError("Unused alignment")
    book = counts.book()
    rotate(book)
    return book


def write(book: Book) -> None:
    """Save the full source-side response table without target contexts."""
    with (DEST / "book.tsv").open("w", encoding="utf-8") as f:
        f.write(
            "\t".join(("source", "short", "count", "pages", "names", *METHODS)) + "\n"
        )
        for (half, s), entry in sorted(book.items()):
            fields = [
                half,
                s,
                str(entry.count),
                str(entry.pages),
                str(entry.competitors),
            ]
            f.write("\t".join((*fields, *(entry.names[m] for m in METHODS))) + "\n")
    for half in HALVES:
        entries = [e for (source, _), e in book.items() if source == half]
        print(
            half, "counts", *(sum(bool(e.names[m]) for e in entries) for m in METHODS)
        )
        print(
            half,
            "preserved rotations",
            sum(
                bool(e.names["near"]) and e.names["near"] == e.names["rotate"]
                for e in entries
            ),
        )


def read() -> Book:
    """Read the fixed extension table keyed only by the source half and visible S."""
    result = {}
    with (DEST / "book.tsv").open(encoding="utf-8") as f:
        if tuple(f.readline().split()[5:]) != METHODS:
            raise ValueError("Unexpected extension header")
        for line in f:
            half, s, count, pages, names, *choices = line.removesuffix("\n").split("\t")
            result[(half, s)] = Entry(
                int(count),
                int(pages),
                int(names),
                dict(zip(METHODS, choices, strict=True)),
            )
    return result


if __name__ == "__main__":
    DEST.mkdir(parents=True, exist_ok=True)
    write(train())
