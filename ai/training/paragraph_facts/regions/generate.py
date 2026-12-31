"""Extend a selected capital run by a second run observed across a connector."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.encyclopedia import tokenize
from ai.training.paragraph_facts.regions.replay import FOLDER, extra_people, load
from ai.training.paragraph_facts.run import lookup
from ai.training.paragraph_facts.transfer.discover import capitals, subjects
from ai.training.paragraph_facts.transfer.extend import TARGET, predict
from ai.training.paragraph_facts.transfer.generate import predictions
from ai.training.paragraph_facts.transfer.pairs import counterpart
from ai.training.paragraph_facts.write import names

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.paragraph_facts.regions.replay import Context
    from ai.training.paragraph_facts.transfer.extend import Completion

OUTPUT = FOLDER / "phrases.jsonl"
PANELS = ("earlier", "extra")
STRICT = "clause_next_strict"


class Start(NamedTuple):
    """Values and positions supplied by the first pass."""

    name: str
    year: str
    strict: bool
    before: str
    lead: str
    opening: str
    row: int
    token: int

    @classmethod
    def from_answer(cls, offer: Completion) -> Start:
        """Keep the previous forecast fixed before looking at the comma."""
        answer = offer.choices.get(TARGET)
        return cls(
            offer.name(TARGET),
            offer.year(TARGET),
            bool(offer.name(STRICT)),
            offer.name("both"),
            offer.name("lead_" + TARGET),
            offer.year("lead_" + TARGET),
            answer.name.paragraph if answer else -1,
            answer.name.token if answer else -1,
        )


class Initial(NamedTuple):
    """The two unaltered forecasts per person."""

    cohort: str
    code: str
    title: str
    page: str
    first: Start
    last: Start


def initial(books: Articles, context: Context) -> Iterator[Initial]:
    """Reuse all earlier predictions. Apply the same rule to the new subjects."""
    for r in predictions("baseball"):
        yield Initial(
            "earlier", r.code, r.title, r.page, *map(Start.from_answer, r.pair)
        )
    more = extra_people()
    pages = lookup(books, more)
    for code, title in more.items():
        page = pages.get(code)
        rows = tuple(books.paragraphs(page)) if page else ()
        pair = [
            Start.from_answer(predict(rows, (), link, context.memory))
            for link in (context.frame.first, context.frame.second)
        ]
        yield Initial("extra", code, title, page.page if page else "", pair[0], pair[1])


class Projections(NamedTuple):
    """Ranked occupants by U, preserving first supporting article on a tie."""

    options: dict[str, list[tuple[str, int, int]]]
    shifted: dict[str, str]
    popular: str
    actual: set[tuple[str, str]]
    moved: set[tuple[str, str]]


def project(context: Context, wanted: set[str]) -> Projections:
    """Use one vote per discovery page for U and V. Rotate only V in a control."""
    order = list(context.identifiers)
    interested = {context.identifiers[n] for n in wanted if n in context.identifiers}
    intact: dict[int, Counter[int]] = defaultdict(Counter)
    moved: dict[int, Counter[int]] = defaultdict(Counter)
    where: dict[tuple[int, int], int] = {}
    pages, left, right = context.pairs
    shifted = context.pairs.displace().lasts
    for p, u, v, new in zip(pages, left, right, shifted, strict=True):
        if u in interested:
            intact[u][v] += 1
            moved[u][new] += 1
            where.setdefault((u, v), p)
    all_names: Counter[int] = Counter(right)
    first = order[all_names.most_common(1)[0][0]]
    return Projections(
        {
            order[u]: [
                (order[v], n, where[(u, v)]) for v, n in candidates.most_common()
            ]
            for u, candidates in intact.items()
        },
        {order[u]: order[c.most_common(1)[0][0]] for u, c in moved.items()},
        first,
        {(order[u], order[v]) for u, v in where},
        {(order[u], order[v]) for u, c in moved.items() for v in c},
    )


def local(rows: Sequence[str], start: Start, mid: str) -> str:
    """Use the next capitalized run only at this same occurrence."""
    if not start.name:
        return ""
    words = rows[start.row].split()
    end = start.token + len(start.name.split())
    if " ".join(words[start.token : end]) != start.name:
        raise ValueError("Different opening occurrence")
    pair = counterpart(words, end)
    if not pair or pair[0] != mid:
        return ""
    _, stop = capitals(words, end + 1)
    return " ".join(words[end + 1 : stop])


def elsewhere(rows: Sequence[str], mass: str, mid: str) -> str:
    """Find the first occurrence of the same U followed by the connector and a run."""
    if not mass:
        return ""
    probe = f"{mass} {mid} "
    for row in rows:
        if probe not in row.casefold():
            continue
        words = row.split()
        for candidate in names(words, 0, 0):
            if candidate.name.casefold() != mass:
                continue
            item = counterpart(words, candidate.stop)
            if item and item[0] == mid:
                return item[1]
    return ""


def spelling(rows: Sequence[str], positions: tuple[str, str, str, str]) -> str:
    """Recover the actual upper- and lowercase letters of a projected second name."""
    left, u, mid, v = positions
    probe = f"{left} {u} {mid} {v}"
    for row in rows:
        if probe not in row.casefold():
            continue
        words = row.split()
        for i, word in enumerate(words):
            if word != left:
                continue
            first, end = capitals(words, i + 1)
            if first == u and counterpart(words, end) == (mid, v):
                _, stop = capitals(words, end + 1)
                return " ".join(words[end + 1 : stop])
    raise ValueError("No source for the chosen pair")


class Extension(NamedTuple):
    """One comma continuation and its controls, with no outside vocabulary."""

    local: str = ""
    anywhere: str = ""
    shared: str = ""
    repeated: str = ""
    shifted: str = ""
    popular: str = ""
    witness: str = ""
    pages: int = 0
    options: int = 0
    corroborated: bool = False
    displaced: bool = False

    def chosen(self) -> str:
        """Prefer an explicit continuation to the projected one."""
        return self.local or self.shared


class Writer:
    """Project the next run from other pages while retaining provenance."""

    def __init__(
        self, books: Articles, context: Context, forecasts: Sequence[Initial]
    ) -> None:
        """Limit the table to observed first names to save space."""
        self.books = books
        self.context = context
        self.left = context.frame.first.left
        self.mid = context.memory.tables["clause"].connector
        wanted = {
            s.name.casefold() for r in forecasts for s in (r.first, r.last) if s.name
        }
        self.motion = project(context, wanted)
        self.cache: dict[str, tuple[str, str]] = {}

    def restore(self, u: str, v: str, p: int) -> tuple[str, str]:
        """Cache only the letters and first page ID of an actual ordered pair."""
        if u not in self.cache:
            page = self.books.at(self.context.pages[p])
            rows = self.books.paragraphs(page)
            chosen = spelling(rows, (self.left, u, self.mid, v))
            self.cache[u] = chosen, page.page
        return self.cache[u]

    def extend(self, rows: Sequence[str], start: Start) -> Extension:
        """Move from city to next name. Stop if neither source supplies a name."""
        if not start.name:
            return Extension()
        u = start.name.casefold()
        current = local(rows, start, self.mid)
        options = self.motion.options.get(u, [])
        direct = witness = repeated = ""
        count = 0
        if options:
            value, count, where = options[0]
            direct, witness = self.restore(u, value, where)
            article = "\n".join(" " + row.casefold() + " " for row in rows)
            repeated = next((v for v, _, _ in options if f" {v} " in article), value)
        pair = u, current.casefold()
        return Extension(
            current,
            elsewhere(rows, u, self.mid),
            direct,
            repeated,
            self.motion.shifted.get(u, ""),
            self.motion.popular,
            witness,
            count,
            len(options),
            pair in self.motion.actual,
            pair in self.motion.moved,
        )


def compose(
    shape: str, mid: str, r: Initial, extensions: tuple[Extension, Extension]
) -> str:
    """Expand each name Collection with the discovered intervening symbol and V."""
    values = {"{subject}": tokenize(r.title)}
    for i, point in enumerate((r.first, r.last)):
        v = extensions[i].chosen()
        values["{name" + str(i) + "}"] = (
            f"{point.name} {mid} {v}" if point.name and v else ""
        )
        values["{year" + str(i) + "}"] = point.year
    result = []
    for word in shape.split():
        value = values.get(word, word)
        if not value:
            return ""
        result.append(value)
    return " ".join(result)


def generate() -> None:
    """Write all forecasts before any state labels are opened."""
    books = Articles("train")
    context = load(books)
    forecasts = list(initial(books, context))
    print("Subjects", len(forecasts), flush=True)
    writer = Writer(books, context, forecasts)
    with OUTPUT.open("w", encoding="utf-8") as stream:
        for r in forecasts:
            rows = books.paragraphs(books.by_id(r.page)) if r.page else []
            pair = writer.extend(rows, r.first), writer.extend(rows, r.last)
            sentence = compose(context.frame.text, writer.mid, r, pair)
            print(
                json.dumps(
                    (r, pair, sentence), ensure_ascii=False, separators=(",", ":")
                ),
                file=stream,
            )


def expected() -> Iterator[tuple[str, str, str]]:
    """Check both rosters, including headings with no article."""
    for label, panel in zip(PANELS, (subjects(), extra_people()), strict=True):
        for k, name in panel.items():
            yield label, k, name


if __name__ == "__main__":
    generate()
