"""Select matched continuations without knowing how any reader would grade them."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.reading.corpus import (
    METHODS,
    Corpus,
    Reply,
    completions,
    display,
    fold,
    rank,
    rows,
)
from ai.training.simple.reading.packets import Trial

if TYPE_CHECKING:
    from ai.training.simple.reading.corpus import (
        Key,
        Words,
    )
    from ai.training.simple.reading.packets import Display

SAMPLES = 32
LABELS = (*METHODS, "author")


def contained(whole: Words, piece: Words) -> bool:
    """Ask whether the entire nonempty proposed text was visible together."""
    n = len(piece)
    return bool(n) and any(whole[i : i + n] == piece for i in range(len(whole) - n + 1))


class Page(NamedTuple):
    """Supply the complete ordinary paragraph and a beginning of the Simple version."""

    who: Key
    source: Words
    simple: Words

    def eligible(self, cut: int) -> bool:
        """Keep a real continuation, even when it is shorter than the horizon."""
        return (
            len(self.simple) > cut
            and len(self.source) <= 192
            and sum(t.isalpha() for t in self.source) >= 8
        )


class Event(NamedTuple):
    """Compare five continuation methods on one article and one cut."""

    page: Page
    cut: int
    selected: bool
    replies: dict[str, Reply]

    def trial(self, view: str) -> Trial:
        """Give each view only the information required for that rubric."""
        if view not in {"flow", "grounding"}:
            raise ValueError(view)
        given = (display(self.page.source),) if view == "grounding" else ()
        prefix = display(self.page.simple[: self.cut])
        answers: dict[str, Display | None] = {}
        for name, reply in self.replies.items():
            answers[name] = (
                None
                if reply.stop == "pass"
                else (*given, prefix, display(reply.text), reply.stop)
            )
        stratum = "different" if self.selected else "random"
        return Trial(self.page.who, f"{stratum}_{self.cut}", answers)


def admit(
    page: Page, cut: int, replies: dict[str, Reply], *, selected: bool
) -> Event | None:
    """Only the enriched sample requires a paired versus base disagreement."""
    if not page.eligible(cut):
        return None
    if set(replies) != set(METHODS):
        raise ValueError("Unexpected writer coverage")
    if selected:
        a, b = replies["paired"], replies["base"]
        if a == b or a.stop == "pass" or b.stop == "pass":
            return None
    author = Reply.reference(page.simple[cut:])
    return Event(page, cut, selected, {**replies, "author": author})


def choose(
    pages: list[Page], results: dict[tuple[int, int], dict[str, Reply]]
) -> list[Event]:
    """Draw the random panel before enriching disagreements on the remaining pages."""
    used: set[Key] = set()
    pool = Counter[str]()
    out: list[Event] = []

    def sort_key(p: Page) -> str:
        return rank("write", p.who.code())

    order = sorted(pages, key=sort_key)
    for selected in (False, True):
        for cut in (8, 0):
            n = 0
            for p in order:
                if not selected and cut != 8 * (int(rank("cut", p.who.code()), 16) % 2):
                    continue
                if p.who in used or not p.eligible(cut):
                    continue
                item = admit(p, cut, results[(p.who.row, cut)], selected=selected)
                if item is None:
                    continue
                pool[f"{'different' if selected else 'random'}_{cut}"] += 1
                if n < SAMPLES:
                    n += 1
                    used.add(p.who)
                    out.append(item)
    print("Generation pool at selection", dict(pool))
    return out


def sample(part: str, *, pilot: bool = False) -> list[Event]:
    """Keep the writer output for every retained candidate separate from its own score."""
    answers = completions(part, pilot=pilot)
    with Corpus(part) as corpus:
        pages = [
            Page(q, fold(a), fold(b))
            for q, a, b in rows(part)
            if b and corpus.eligible(q)
        ]
    events = choose(pages, answers)
    if part == "reserve":
        return [q for q in events if q.selected]
    return events
