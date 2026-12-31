"""Reuse a discovered position to filter, extend or decline a name proposal."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.paragraph_facts.transfer.pairs import counterpart
from ai.training.paragraph_facts.transfer.returning import (
    BASES,
    LIMIT,
    UNSEEN,
    columns,
    direct,
    middle,
)
from ai.training.paragraph_facts.write import Article, Offer, from_opening

if TYPE_CHECKING:
    from ai.training.paragraph_facts.learn import Document
    from ai.training.paragraph_facts.write import Link

type Choices = dict[str, Offer | None]
TARGET = "clause_next_expand"


class Earliest(NamedTuple):
    """First passes supplying this spelling on either side of the connector."""

    u: int = UNSEEN
    v: int = UNSEEN
    displaced_u: int = UNSEEN
    displaced_v: int = UNSEEN


class Positions(NamedTuple):
    """One observed intervening symbol and its two aligned positions."""

    connector: str
    words: dict[str, Earliest]

    @classmethod
    def load(cls, source: str) -> Positions:
        """Read discoveries without opening any scoring data."""
        with middle(source).open(encoding="utf-8") as stream:
            between = next(stream).split("\t")[0]
        words: dict[str, Earliest] = {}
        with columns(source).open(encoding="utf-8") as stream:
            for line in stream:
                name, a, b, c, d = line.rstrip("\n").split("\t")
                words[name] = Earliest(int(a), int(b), int(c), int(d))
        return cls(between, words)


class Discovery(NamedTuple):
    """Keep each source of initial names and its controls apart."""

    tables: dict[str, Positions]
    controls: dict[str, set[str]]

    @classmethod
    def load(cls) -> Discovery:
        """Confirm that the two independent starts discover the same connector."""
        sources = {s: Positions.load(s) for s in BASES}
        if len({t.connector for t in sources.values()}) != 1:
            raise ValueError("Incompatible positions")
        vocab = direct()
        seeded = {k for k, vol in sources["prompt"].words.items() if vol.u == 0}
        if seeded != vocab.pop("prompt"):
            raise ValueError("Different names at position zero")
        return cls(sources, vocab)


class Candidate(NamedTuple):
    """An occurrence relative to the earlier origins and the new observation."""

    offer: Offer
    in_position: bool
    following: str

    def rank(self) -> tuple[bool, tuple[int, int, int, int]]:
        """Give prior occupants first claim, then honor the original priority."""
        return self.in_position, self.offer.priority()

    def supports(self, memory: Discovery) -> set[str]:
        """Look up this occurrence and, when present, its right-hand counterpart."""
        text = self.offer.name.name.casefold()
        tags = {m for m, words in memory.controls.items() if text in words}
        if self.following:
            tags.add("shape")
        for source, table in memory.tables.items():
            a = table.words.get(text, Earliest())
            b = table.words.get(self.following, Earliest())
            if a.u == 0:
                tags.add(source + "0")
            if a.u <= 1:
                tags.add(source + "_name")
            if a.u == 0 or b.v <= 1:
                tags.add(source + "_next")
            if a.u == 0 or self.following:
                tags.add(source + "_shape")
            if a.u == 0 or b.displaced_v <= 1:
                tags.add(source + "_shift")
            if a.u == 0 or (a.u <= 1 and b.v <= 1):
                tags.add(source + "_confirmed")
            if min(a.displaced_u, b.displaced_v) <= 1:
                tags.add(source + "_rotated")
            for stage in range(1, LIMIT + 1):
                if min(a.u, b.v) <= stage:
                    tags.add(source + str(stage))
        return tags


def contenders(
    article: Article, rows: Document, link: Link, number: str, connector: str
) -> list[Candidate]:
    """Collect all names satisfying the original word or decimal condition."""
    out = []
    for span in article.intervals:
        word = article.closest(span, link.proposed, "sentence", 1)
        date = article.closest(span, number, "sentence", 0)
        if word is None and date is None:
            continue
        stop = span.token + span.stop - span.start
        pair = counterpart(rows[span.paragraph].split(), stop)
        following = pair[1] if pair and pair[0] == connector else ""
        out.append(
            Candidate(Offer(span, word, date), span.before == link.left, following)
        )
    return sorted(out, key=Candidate.rank, reverse=True)


def choose(items: list[Candidate], memory: Discovery) -> Choices:
    """Compare position preference, expansion, and returning no name without support."""
    basic = items[0].offer if items and items[0].in_position else None
    proposals: dict[str, Candidate] = {}
    for item in items:
        for tag in item.supports(memory):
            proposals.setdefault(tag, item)
    methods = ["shape", "other", "reverse"]
    for source in BASES:
        methods.extend(source + str(j) for j in range(LIMIT + 1))
        methods.extend(
            source + ending
            for ending in (
                "_next",
                "_name",
                "_rotated",
                "_shift",
                "_shape",
                "_confirmed",
            )
        )
    output: Choices = {"both": basic}
    for k in methods:
        match = proposals.get(k)
        proof = match.offer if match else None
        output[k] = proof if match and match.in_position else basic
        output[k + "_expand"] = proof or basic
        if k.endswith("_next") or k in {source + "1" for source in BASES}:
            output[k + "_strict"] = proof
    return output


class Completion(NamedTuple):
    """One decimal estimate and one name per comparison, with their positions."""

    dates: dict[str, str]
    choices: Choices

    def name(self, method: str) -> str:
        """Extract the whole name or an empty string at an abstention."""
        proposal = self.choices.get(method)
        return proposal.name.name if proposal else ""

    def year(self, method: str) -> str:
        """Never supply a later source when generating from the opening."""
        if method.startswith(("lead", "opening")):
            return self.dates.get("opening", "")
        if method.startswith("displaced"):
            return self.dates.get("displaced", "")
        return self.dates.get("selected", "")


def predict(
    rows: Document, alternate: Document, link: Link, memory: Discovery
) -> Completion:
    """Use only the selected article for the main decision and its shorter tests."""
    if not rows:
        return Completion({}, {})
    dates = from_opening(rows, link)
    year = dates.chosen().value
    year0 = dates.opening.value
    article = Article(rows)
    mid = memory.tables["clause"].connector
    choices = choose(contenders(article, rows, link, year, mid), memory)
    origin = link.proposed
    left = link.left
    if article.choose(origin, left, year) != choices["both"]:
        raise ValueError("Changed original ranking")
    choices.update(
        first=article.choose("", left, unit="first"),
        word=article.choose(origin, left),
        number=article.choose("", left, year),
        opening=article.choose(origin, left, year0),
        crossed=article.choose(origin, left, dates.crossed().value),
        no_left=article.choose(origin, "", year),
        paragraph=article.choose(origin, left, year, unit="paragraph"),
    )
    units = {"lead": rows[:1]}
    if alternate:
        units["displaced"] = (rows[0], *alternate[1:])
    estimates = {"selected": year, "opening": year0}
    for label, partial in units.items():
        truncated = Article(partial)
        old = from_opening(partial, link).chosen().value
        abridged = choose(contenders(truncated, partial, link, old, mid), memory)
        for method in ("both", TARGET, "clause1_expand", "prompt_next_expand"):
            choices[label + "_" + method] = abridged[method]
        estimates[label] = old
    return Completion(estimates, choices)
