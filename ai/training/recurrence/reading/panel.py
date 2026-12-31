"""Choose one opening per page and reconstruct a control from its first witness."""

from __future__ import annotations

from hashlib import sha256
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.recurrence.ledger import DATA, SOURCE, load, trials
from ai.training.recurrence.policy import use

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.recurrence.ledger import Seq, Trial

N = {"dev": 48, "test": 512}
SUPPLEMENT = {"dev": 0, "test": 192}
WRITERS = ("move", "suffix", "literal", "donor", "author")
END = "<paragraph-end>"


def digest(text: str) -> str:
    """Keep the sampling and assignment keys independent."""
    return sha256(text.encode()).hexdigest()


def majority(t: Trial) -> bool:
    """Check whether more than half of all eligible sites voted for this output."""
    return t.vote("move").count * 2 > int(t.data["sites"])


def choose(
    rows: Iterable[Trial], pages: list[str], split: str, *, every: bool = False
) -> list[Trial]:
    """Select using only page ID, position and sealed votes for Move."""
    if len(set(pages)) != len(pages):
        raise ValueError("Expected one introduction per page")
    pool: dict[str, tuple[str, Trial]] = {}
    positions = 0
    for t in rows:
        if use(t.vote("move")):
            positions += 1
            page = pages[t.row]
            rank = digest(f"position/{page}/{t.cut}")
            if page not in pool or rank < pool[page][0]:
                pool[page] = rank, t
    ordered = sorted(pool, key=lambda p: digest("article/" + p))
    if every:
        return [pool[p][1] for p in ordered]
    selected = [pool[p][1] for p in ordered[: N[split]]]
    high = [pool[p][1] for p in ordered[N[split] :] if majority(pool[p][1])]
    additional = high[: SUPPLEMENT[split]]
    print(
        split,
        positions,
        "openings",
        len(ordered),
        "pages",
        len(selected),
        "sample",
        sum(majority(r) for r in selected),
        "+",
        len(high),
        "majorities",
        len(additional),
        "supplement",
    )
    return selected + additional


def confirm(t: Trial, line: Seq, site: Seq) -> Seq:
    """Use the selected donor's words and verify the change of X at the stated position."""
    _, q, w, step = site
    tail = line[q:]
    if (
        w < 1
        or 0 in line
        or step != t.vote("move").step
        or tail[step : step + w] != line[:w]
        or any(tail[i : i + w] == line[:w] for i in range(step))
    ):
        raise ValueError("Incorrect donor")
    x = t.visible[: int(t.data["w"])]
    rebuilt = (*tail[:step], *x, *tail[step + w :], 0)[:6]
    if rebuilt != t.replies["move"]:
        raise ValueError("Incorrect transfer")
    return (*tail, 0)[:6]


class Donors:
    """Read only the witness rows needed for this sample."""

    def __init__(self) -> None:
        """Open ordered sites and the casefolded training corpus."""
        self.sites = memoryview(mapped(DATA / "sites")).cast("I")
        self.starts = memoryview(mapped(SOURCE / "index" / "starts")).cast("I")
        self.text = memoryview(mapped(SOURCE / "index" / "text")).cast("I")

    def reply(self, t: Trial) -> tuple[Seq, int]:
        """Recreate the first six original tokens up to and including End."""
        i = t.vote("move").first * 4
        site = tuple(self.sites[i : i + 4])
        r = site[0]
        line = tuple(self.text[self.starts[r] : self.starts[r + 1] - 1])
        return confirm(t, line, site), site[2]


class Item(NamedTuple):
    """One prefix, every competing response and two optional marked readings."""

    page: str
    t: Trial
    donor_width: int
    proposals: dict[str, Seq]

    @property
    def w(self) -> int:
        """The number of tokens in X."""
        return int(self.t.data["w"])

    @property
    def h(self) -> int:
        """The start of X among Move's six positions."""
        return self.t.vote("move").step

    def again(self, name: str) -> int | None:
        """Locate the first complete occurrence of X in the proposed six positions."""
        z = self.proposals[name]
        x = self.t.visible[: self.w]
        return next((i for i in range(len(z)) if z[i : i + self.w] == x), None)

    def roles(self) -> Iterator[tuple[str, int]]:
        """Mark the transferred occurrence and the author's first full one, if present."""
        if self.h + self.w <= 6:
            yield "move", self.h
        r = self.again("author")
        if r is not None:
            yield "author", r


def panel(split: str, *, every: bool = False) -> tuple[list[Item], list[str]]:
    """Keep full openings and explicit End for every method including the author."""
    v = load(split)
    pages = (SOURCE / f"{split}.ids").read_text(encoding="utf-8").splitlines()
    sample = choose(trials(split, v), pages, split, every=every)
    donor = Donors()
    result = []
    for t in sample:
        raw, w = donor.reply(t)
        responses = {
            "move": t.replies["move"],
            "suffix": t.replies["end_whole"],
            "literal": t.replies["literal"],
            "donor": raw,
            "author": t.answer,
        }
        for z in responses.values():
            if not z or len(z) > 6 or (len(z) < 6 and z[-1] != 0) or 0 in z[:-1]:
                raise ValueError("Invalid continuation")
        result.append(Item(pages[t.row], t, w, responses))
    return result, v.words


def shape(x: tuple[str, ...], title: tuple[str, ...]) -> str:
    """Preserve all words and punctuation, including title disambiguators."""
    if title == x:
        return "title"
    if title[: len(x)] == x:
        return "part"
    if title and x[: len(title)] == title:
        return "long"
    return "other"


def shapes(items: list[Item], v: list[str], split: str) -> dict[str, str]:
    """Compare X with the complete hidden title only in scoring."""
    headings = (
        (SOURCE / f"{split}.titles").read_text(encoding="utf-8").casefold().splitlines()
    )
    return {
        i.page: shape(
            tuple(v[x] for x in i.t.visible[: i.w]), tuple(headings[i.t.row].split())
        )
        for i in items
    }
