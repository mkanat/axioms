"""Check proposed reversals from raw paragraphs and count direct paired contrasts."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.initials.collect import observed
from ai.training.initials.inventory import following
from ai.training.initials.realign.inverse import writable
from ai.training.initials.realign.learn import HALVES
from ai.training.initials.realign.paths import paths, portion
from ai.training.initials.realign.transfer.build import DEST, READINGS, read
from ai.training.initials.realign.transfer.predict import HEADER
from ai.training.initials.score import Comparison

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.initials.collect import Words
    from ai.training.initials.realign.transfer.build import Keys
    from ai.training.initials.realign.transfer.score import Trial


type Link = tuple[str, str, str]


class Location(NamedTuple):
    """Locate a phrase directly in the paragraph source."""

    page: str
    row: int
    col: int


def openings() -> Iterator[Trial]:
    """Include every opening where a direct assignment comparison can change anything."""
    with (DEST / "outputs.tsv").open(encoding="utf-8") as f:
        if tuple(f.readline().split()) != HEADER:
            raise ValueError("Misaligned header")
        for line in f:
            d = dict(zip(HEADER, line.removesuffix("\n").split("\t"), strict=True))
            if any(d[k] for k in READINGS):
                yield d


def raw(articles: Articles, where: Location) -> Words:
    """Inspect this paragraph at the indicated mark, without target filtering."""
    page = articles.by_row(where.row)
    words = tuple(articles.paragraphs(page)[where.row - page.first].split())
    if where.page != page.page or words[where.col] != "(":
        raise ValueError("Missed parenthesis")
    return words


def evidence(articles: Articles, keys: set[Keys]) -> dict[Link, Location]:
    """Rederive all leading names directly from the previous experiment's raw masks."""
    labels = {s for _, s in keys}
    names: dict[Keys, Counter[str]] = defaultdict(Counter)
    pages: dict[Link, set[str]] = defaultdict(set)
    witness = {}
    for r in observed():
        if r.word not in labels or not r.mask:
            continue
        page = articles.by_row(r.row).page
        source = HALVES[portion(page) // 2]
        k = (source, r.word)
        if k not in keys:
            continue
        name = writable(" ".join(r.prior[-len(r.mask) :]))
        if name:
            names[k][name] += 1
            pages[(*k, name)].add(page)
        for mask in paths(r.prior, r.word):
            phrase = " ".join(r.prior[-len(mask) :])
            witness.setdefault((*k, phrase), Location(page, r.row, r.column))
    book = read()
    for k in keys:
        choices = names[k]
        winner = min(choices, key=lambda v, c=choices: (-c[v], v)) if choices else ""
        e = book[k]
        if (winner, choices[winner], len(pages[(*k, winner)]), len(choices)) != (
            e.names["near"],
            e.count,
            e.pages,
            e.competitors,
        ):
            raise ValueError("Nearest agreement failed")
        for method in READINGS:
            label = e.names[method]
            if label and (*k, label) not in witness:
                raise ValueError("Unattested expansion")
    print("query spellings by direction", len(keys), "all leading names verified")
    return witness


def inspect(articles: Articles, key: Link, location: Location) -> None:
    """Check the source text of each unique selected L ( S ) literally."""
    source, s, name = key
    if HALVES[portion(location.page) // 2] != source:
        raise ValueError("Wrong source")
    words = raw(articles, location)
    i = location.col
    if words[i + 1 : i + 3] != (s, ")") or words[i - len(name.split()) : i] != tuple(
        name.split()
    ):
        raise ValueError("Invalid source passage")


def next_positions(d: Trial, name: str) -> tuple[str, str, str]:
    """Use parent first positions if the reversal itself was absent."""
    if not name:
        return d["vote_z"], d["vote_pair"], ""
    words = name.split()
    return words[0], " ".join(words[:2]), name


def name_after(words: Words) -> str:
    """Return a whole 2-10-token passage up to its actual closing parenthesis."""
    if ")" not in words[:11]:
        return "\0"
    i = words.index(")")
    name = writable(" ".join(words[:i]))
    return name if i >= 2 and name else "\0"


class Check:
    """Recreate primary totals with no stored goals and inspect affected spellings."""

    def __init__(self) -> None:
        """Use original source and target coordinates, with separate reader counts."""
        self.total: Counter[str] = Counter()
        self.pairs: dict[tuple[str, str], Comparison] = defaultdict(Comparison)
        self.sizes: Counter[int] = Counter()
        self.names: set[tuple[str, str]] = set()
        self.examples: dict[str, int] = Counter()
        self.traces: list[tuple[str | int, ...]] = []

    def count(self, d: Trial, right: Words) -> None:
        """Pair Cross against each direct rule on exactly the same openings."""
        actual = following(right, 1), following(right, 2), name_after(right)
        new = next_positions(d, d["cross"])
        for method in READINGS:
            if method == "cross":
                continue
            other = next_positions(d, d[method])
            for i, head in enumerate(("z", "pair", "full")):
                self.pairs[(method, head)].add(d["short"], new[i], other[i], actual[i])
        if d["near"]:
            self.total["proposals"] += 1
            self.total["old pair"] += d["vote_pair"] == actual[1]
            self.total["new pair"] += next_positions(d, d["near"])[1] == actual[1]
            full = (*tuple(d["near"].split()), ")")
            if full == right[: len(full)]:
                self.sizes[len(full) - 1] += 1
                self.names.add((d["short"], d["near"]))

    def trace(self, d: Trial, right: Words, source: dict[Link, Location]) -> None:
        """Save a few illustrative coordinates for checking both directions of use."""
        goal = name_after(right)
        kind = ""
        method = "near"
        if goal == d["cross"] and goal != d["near"]:
            method = "cross"
            kind = "realigned"
        elif (
            d["near"]
            and goal == d["near"]
            and d["seen"] == "0"
            and len(goal.split()) >= len(d["short"]) + 2
        ):
            kind = "extended"
        elif (
            d["near"]
            and goal != d["near"]
            and d["vote_pair"] == following(right, 2)
            and d["seen"] != "0"
        ):
            kind = "lost"
        if kind and self.examples.get(kind, 0) < 5:
            self.examples[kind] = self.examples.get(kind, 0) + 1
            src = source[(d["source"], d["short"], d[method])]
            self.traces.append(
                (kind, d["short"], d["page_id"], d["row"], d["column"], *src)
            )

    def report(self) -> None:
        """Count exact long names by length, retaining all punctuation in the span."""
        print(
            "raw paragraphs",
            sorted(self.total.items()),
            "full",
            self.sizes.total(),
            "distinct pairs",
            len(self.names),
        )
        print("name lengths", sorted(self.sizes.items()))
        print(
            "cross vs head changed gained lost net labels+ labels0 labels- omit_min omit_max"
        )
        for key, comparison in sorted(self.pairs.items()):
            print("cross", *key, *comparison.totals())
        print("case short page row col source_page source_row source_col")
        for line in self.traces:
            print(*line)


def check() -> None:
    """Examine source choices, target continuations and direct differences."""
    articles = Articles("train")
    keys = {(d["source"], d["short"]) for d in openings()}
    witnesses = evidence(articles, keys)
    traced = set()
    totals = Check()
    for d in openings():
        for method in READINGS:
            k = d["source"], d["short"], d[method]
            if d[method] and k not in traced:
                inspect(articles, k, witnesses[k])
                traced.add(k)
        loc = Location(d["page_id"], int(d["row"]), int(d["column"]))
        words = raw(articles, loc)
        if (
            words[loc.col - 1] != d["short"]
            or HALVES[portion(loc.page) // 2] == d["source"]
        ):
            raise ValueError("Unverified test context")
        right = words[loc.col + 1 :]
        totals.count(d, right)
        totals.trace(d, right, witnesses)
    print("distinct source passages", len(traced))
    totals.report()


if __name__ == "__main__":
    check()
