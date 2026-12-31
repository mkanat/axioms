"""Hold the article opening fixed while changing the available training articles."""

from __future__ import annotations

from bisect import bisect_left
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.free.reading.design import Form, Panel, Trial, key
from ai.training.prose.free.reading.material import FIRST, LAST, OMITTED, WIDTH, Answer
from ai.training.prose.free.reading.packets import WINDOWS, Book, arrange, prepare
from ai.training.prose.free.sample import read
from ai.training.prose.scale.shared import draw, sample
from ai.training.prose.scale.write.ledger import check, decisions, placements, root
from ai.training.prose.scale.write.observations import Author

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.free.reading.checks import Display
    from ai.training.prose.free.reading.material import Words
    from ai.training.prose.free.sample import Opening


SIZES = ("a64", "b64", "full")
GROUPS = {"sample": 200, "late": 48, "same": 48}
REHEARSAL = {"sample": 6, "late": 2, "same": 2}


class Drafts(NamedTuple):
    """One fixed opening and two writer decisions, without the author's reply."""

    q: Opening
    small: Answer
    full: Answer
    side: str
    width: int
    larger: int


class Study(NamedTuple):
    """Separate readers for the main trial and the identical-output control."""

    main: Book
    repeat: Book
    choices: dict[int, Drafts]

    def metadata(self) -> str:
        """Keep sizes and widths out of displayed prompts and reader grades."""
        lines = ["n\tpage\tside\twidth\tlarger"]
        for i, d in sorted(self.choices.items()):
            lines.append(f"{i}\t{d.q.page}\t{d.side}\t{d.width}\t{d.larger}")
        return "\n".join(lines) + "\n"


def available(base: Path, split: str) -> list[Drafts]:
    """Use only the sealed decisions to define which cases can be read."""
    target = root(base, split)
    questions = list(read(sample(base, split, "free")))
    if len({o.n for o in questions}) != len(questions) or len(
        {o.page for o in questions}
    ) != len(questions):
        raise ValueError("Repeated free opening")
    widths = {}
    votes = {}
    for tag in SIZES:
        folder = target / tag
        check(folder)
        if list(read(folder / "free" / "openings.tsv")) != questions:
            raise ValueError("Changed openings")
        widths[tag] = {p.n: p.width for p in placements(folder)}
        votes[tag] = dict(decisions(folder / "free", "text6", limit=36))
        if list(votes[tag]) != [o.n for o in questions]:
            raise ValueError("Misaligned continuations")
    result = []
    for q in questions:
        side = SIZES[draw("read_side", q.page, 2)]
        w = widths[side][q.n]
        v = widths["full"][q.n]
        if w > v:
            raise ValueError("Shrinking alignment")
        result.append(
            Drafts(
                q, Answer(*votes[side][q.n]), Answer(*votes["full"][q.n]), side, w, v
            )
        )
    return result


def eligible(group: str, d: Drafts) -> bool:
    """Assign eligibility without access to later words or judgments."""
    if group == "sample":
        return True
    if group == "same":
        return d.small == d.full and len(d.full.words) >= 7
    if group == "late":
        return (
            d.small != d.full
            and len(d.small.words) >= 6
            and d.small.at(6) == d.full.at(6)
        )
    raise ValueError(group)


def choose(rows: list[Drafts], targets: dict[str, int]) -> dict[str, list[Drafts]]:
    """Preserve the random panel and prevent double use of an article."""
    chosen = {}
    seen: set[int] = set()
    for group, count in targets.items():
        pool = (d for d in rows if d.q.page not in seen and eligible(group, d))
        take = sorted(pool, key=lambda d: key("scale", group, d.q.page, d.q.n))[:count]
        chosen[group] = take
        seen.update(d.q.page for d in take)
    return chosen


def supplied(source: Author, q: Opening) -> Words:
    """Prepare the same supplied text for all three replies at one opening."""
    start = source.starts[bisect_left(source.pages, q.page)]
    end = source.starts[q.row] + q.cut
    if end - start <= WIDTH:
        return tuple(source.words[start:end])
    return (
        *source.words[start : start + FIRST],
        OMITTED,
        *source.words[end - LAST : end],
    )


def build(
    rows: list[Drafts], chosen: dict[str, list[Drafts]], source: Author
) -> list[Panel]:
    """Open author answers only after the disjoint draws have been made."""
    panels = []
    used: set[int] = set()
    for group, entries in chosen.items():
        trials = []
        for d in entries:
            item = source.annotate(d.q, "free")
            words = supplied(source, d.q)
            forms = {
                "small": Form(words, d.small),
                "full": Form(words, d.full),
                "author": Form(words, Answer(*item.goal)),
            }
            trials.append(Trial(d.q, forms, "clear" in item.scopes))
        permitted = sum(d.q.page not in used and eligible(group, d) for d in rows)
        panels.append(Panel(group, len(rows), len(rows) - len(used), permitted, trials))
        used.update(t.q.page for t in trials)
    return panels


def second(main: Book) -> Book:
    """Ask two additional readers about the same displayed words."""
    cases = next(p for p in main.panels if p.name == "same")
    pages: dict[Display, set[int]] = defaultdict(set)
    trials = []
    views = {}
    for t in cases.cases:
        if t.forms["small"] != t.forms["full"]:
            raise ValueError("Changed control answer")
        trials.append(Trial(t.q, {"full": t.forms["full"]}, t.clean))
        for w in WINDOWS:
            k = (cases.name, t.q.n, "full", w)
            v = main.views[k]
            pages[v].add(t.q.page)
            views[k] = v
    packets = [*arrange(pages, 2), *arrange(pages, 3)] if pages else []
    return Book([cases._replace(cases=trials)], views, packets)


def design(base: Path, split: str, *, pilot: bool) -> Study:
    """Bind the complete reading sample before any assignments are released."""
    entries = available(base, split)
    chosen = choose(entries, REHEARSAL if pilot else GROUPS)
    panels = build(entries, chosen, Author(base, split))
    main = prepare(panels, base, split)
    return Study(
        main, second(main), {d.q.n: d for group in chosen.values() for d in group}
    )
