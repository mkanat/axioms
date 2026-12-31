"""Withhold a further set of headings from all the learned positions."""

from __future__ import annotations

from array import array
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import DEST, tokenize
from ai.training.paragraph_facts.baseball.extra import OUTPUTS, verify
from ai.training.paragraph_facts.learn import OUT, collect
from ai.training.paragraph_facts.placements import observations
from ai.training.paragraph_facts.transfer.clauses import LOCAL, leaders
from ai.training.paragraph_facts.transfer.discover import (
    PANEL,
    Basis,
    Pattern,
    occurrences,
    predecessors,
    skip,
    subjects,
    subtract,
)
from ai.training.paragraph_facts.transfer.extend import Discovery, Earliest, Positions
from ai.training.paragraph_facts.transfer.generate import Frame
from ai.training.paragraph_facts.transfer.pairs import SOURCE, neighbors
from ai.training.paragraph_facts.transfer.returning import (
    UNSEEN,
    aligned,
    connectors,
    records,
    visits,
)
from ai.training.paragraph_facts.write import Rules, names

if TYPE_CHECKING:
    from ai.training.corpus.articles.lookup import Articles, Page
    from ai.training.paragraph_facts.placements import Role
    from ai.training.paragraph_facts.transfer.discover import Count
    from ai.training.paragraph_facts.transfer.pairs import Neighbors
    from ai.training.paragraph_facts.transfer.returning import Evidence

FOLDER = OUT / "regions"
FILTERED = FOLDER / "pairs.tsv"


def extra_people() -> dict[str, str]:
    """Use the second roster with no article or reference-based screening."""
    leaf = "extra-people.tsv"
    data = (PANEL / leaf).read_bytes()
    verify(leaf, data, OUTPUTS[leaf])
    return dict(s.split("\t") for s in data.decode().splitlines())


class Split(NamedTuple):
    """Prior positions, the new withheld rows and all withheld player headings."""

    original: array[int]
    newly: dict[int, Page]
    excluded: list[Page]


def split(books: Articles) -> Split:
    """Recover the original ordinal in the first study's materialized pairs."""
    old = skip()
    first = {tokenize(v).casefold() for v in subjects().values()}
    second = {tokenize(v).casefold() for v in extra_people().values()}
    if second & old:
        raise ValueError("Overlapping roster")
    original = array("I", [0])
    newly = {}
    removed = []
    with (DEST / "train.titles").open(encoding="utf-8") as stream:
        for i, line in enumerate(stream):
            name = line.rstrip().casefold()
            if name not in old:
                original.append(i)
            if name in first or name in second:
                page = books.at(i)
                removed.append(page)
                if name in second:
                    newly[len(original) - 1] = page
    if len(original) != 6_240_668:
        raise ValueError("Changed discoveries")
    print(
        "New omissions",
        len(newly),
        "prior discovery rows",
        len(original) - 1,
        flush=True,
    )
    return Split(original, newly, removed)


def recurring(books: Articles, cut: Split) -> Rules:
    """Recreate earlier observations after subtracting the union of held-out votes."""
    learned = Rules(1)
    counts: Count = Counter()
    reduction: dict[Role, Counter[str]] = defaultdict(Counter)
    for page in cut.excluded:
        rows = books.paragraphs(page)
        for key, words in collect(rows).items():
            counts.update((*key, word) for word in words)
        for tag, offers in observations(rows, learned.prose).items():
            reduction[tag].update(offers)
    prose = subtract(counts, "long")
    old = {tag: p.cue for tag, p in learned.prose.origins.items()}
    if old != {tag: p.cue for tag, p in prose.origins.items()}:
        raise ValueError("Need new alignments")
    learned.prose = prose
    learned.labels = [subtract(counts, v) for v in ("left", "right")]
    learned.left = predecessors(reduction)
    return learned


def remaining(removed: Counter[Pattern], terms: Counter[tuple[str, str]]) -> set[str]:
    """Restore initial names from the reduced clause counts."""
    frames = leaders()
    # The second-place support before removal is an upper bound afterwards.
    with LOCAL.with_name("sentences.tsv").open(encoding="utf-8") as stream:
        for line in stream:
            tag, phrase, num = line.rstrip("\n").split("\t")
            best, total = frames[tag]
            if phrase != best and total - removed[(tag, best)] <= max(1, int(num)):
                raise ValueError("Reconsider the leading frames")
    accepted = set[str]()
    with LOCAL.open(encoding="utf-8") as stream:
        for line in stream:
            role, name, count = line.rstrip("\n").split("\t")
            remain = int(count) - terms.pop((role, name), 0)
            if remain < 0:
                raise ValueError("Incorrect reduction")
            if remain:
                accepted.add(name)
    if terms:
        raise ValueError("Missing clause witness")
    return accepted


def filter_pairs(blocked: set[tuple[int, Neighbors]], cut: Split) -> None:
    """Check the exact contribution to remove from the pair observations."""
    FOLDER.mkdir(exist_ok=True, parents=True)
    with FILTERED.open("w", encoding="utf-8") as target:
        for i, u, k, v in records(SOURCE):
            if i in cut.newly:
                blocked.remove((i, (u, k, v)))
            else:
                print(i, u, k, v, sep="\t", file=target)
    if blocked:
        raise ValueError("Mismatch in held-out pair table")


def prune(books: Articles, cut: Split, basis: Basis) -> set[str]:
    """Remove every new heading from the leading frames and observed pairs."""
    frames = leaders()
    removed: Counter[Pattern] = Counter()
    terms: Counter[tuple[str, str]] = Counter()
    blocked: set[tuple[int, Neighbors]] = set()
    for ordinal, page in cut.newly.items():
        rows = tuple(books.paragraphs(page))
        found = set[tuple[str, str]]()
        observed = set[Pattern]()
        for (group, shape), words in occurrences(rows, basis):
            observed.add((group, shape))
            if group in frames and frames[group][0] == shape:
                actual = [span.name.casefold() for span in names(words, 0, 0)]
                found.update(zip(group, actual[1:], strict=True))
        removed.update(observed)
        terms.update(found)
        for row in rows:
            blocked.update((ordinal, p) for p in neighbors(row.split(), basis.left))
    accepted = remaining(removed, terms)
    print(
        "Names in the three leading patterns",
        len(accepted),
        "pair observations removed",
        len(blocked),
        flush=True,
    )
    filter_pairs(blocked, cut)
    return accepted


class Context(NamedTuple):
    """Discovery observations and the rules for applying them to new subjects."""

    frame: Frame
    memory: Discovery
    pages: array[int]
    pairs: Evidence
    identifiers: dict[str, int]


def load(books: Articles) -> Context:
    """Establish the positions and order of all occurrences without external answers."""
    cut = split(books)
    learned = recurring(books, cut)
    basis = Basis.inferred(learned)
    frame = Frame.load(learned)
    known = prune(books, cut, basis)
    mid = connectors(FILTERED, known)[0]
    print("Most frequent connector", mid, flush=True)
    ids = {k: i for i, k in enumerate(sorted(known))}
    table = aligned(FILTERED, mid[0], ids)
    initial = bytearray(len(known)) + bytearray([UNSEEN]) * (len(ids) - len(known))
    early = visits(table, initial)
    support = {k: Earliest(early.first[i], early.last[i]) for k, i in ids.items()}
    memory = Discovery({"clause": Positions(mid[0], support)}, {})
    return Context(frame, memory, cut.original, table, ids)
