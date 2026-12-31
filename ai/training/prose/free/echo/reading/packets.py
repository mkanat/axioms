"""Keep unmarked readings independent of the marked recurrence judgments."""

from __future__ import annotations

from collections import Counter, defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.free.echo.reading.design import ORIGINAL, Pair, first_pair
from ai.training.prose.free.reading.checks import CHECKS, Display, Probe
from ai.training.prose.free.reading.design import key
from ai.training.prose.free.reading.material import (
    FIRST,
    LAST,
    LIMIT,
    OMITTED,
    SHORT,
    WIDTH,
    Answer,
    Vocabulary,
)
from ai.training.prose.free.reading.packets import (
    Book,
    Packet,
    arrange,
    identify,
    verify_context,
)

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.free.echo.reading.changes import Changes
    from ai.training.prose.free.reading.design import Form, Panel
    from ai.training.prose.free.reading.material import Words
    from ai.training.prose.free.reading.packets import Exposure

REJECTED = -2
MARKED = -1
WHOLE = 0


def extend(given: Words, addition: Words) -> Words:
    """Move the visible cut forward while keeping the same context budget."""
    joined = given + addition
    if len(joined) <= WIDTH:
        return joined
    return (*joined[:FIRST], OMITTED, *joined[-LAST:])


def display(vocab: Vocabulary, given: Words, a: Answer) -> Display:
    """Show actual words, marking only an intentional End."""
    close = "end" if a.stop == "End" else "open"
    return Display(vocab.show(given), vocab.show(a.words), close)


def marked(view: Display, pair: Pair) -> Display:
    """Leave every word in place, including positions belonging to both spans."""
    words = view.candidate.split(" ")
    a, b = pair
    if (
        not 0 <= a < b <= len(words) - SHORT
        or words[a : a + SHORT] != words[b : b + SHORT]
    ):
        raise ValueError("Displayed spans do not repeat")
    before = {a: "[A]", b: "[B]"}
    after = {a + SHORT - 1: "[/A]", b + SHORT - 1: "[/B]"}
    result = []
    for i, word in enumerate(words):
        if i in before:
            result.append(before[i])
        result.append(word)
        if i in after:
            result.append(after[i])
    return Display(view.context, " ".join(result), view.close)


def probe(mark: str, context: str, six: str, between: str, tail: str) -> Probe:
    """Build a synthetic purpose control from two intact copies of a six."""
    if len(six.split()) != SHORT:
        raise ValueError("A check needs exactly six repeated positions")
    gap = between.split()
    words = " ".join([six, *gap, six, tail])
    view = marked(Display(context, words, "end"), Pair(0, SHORT + len(gap)))
    return Probe(view, 0, mark)


PROBES = (
    probe(
        "P",
        "the library has winter and summer hours .",
        "in winter the main reading room",
        "opens at eight .",
        "closes at six .",
    ),
    probe(
        "P",
        "the two sides had different expectations .",
        "the captain of the home team",
        "expected a draw .",
        "later admitted that the victory surprised him .",
    ),
    probe(
        "P",
        "the committee compared the two years .",
        "the total cost of the project",
        "in may was 80 pounds .",
        "by december had risen to 95 pounds .",
    ),
    probe(
        "P",
        "two plays used separate casts .",
        "the part of the town doctor",
        "went to li in the comedy .",
        "went to beck in the tragedy .",
    ),
    probe(
        "D",
        "the price of admission was",
        "two pounds for an adult and",
        "",
        "one pound for a child .",
    ),
    probe(
        "D",
        "in june the group",
        "began work on the first of",
        "",
        "the new buildings .",
    ),
    probe(
        "D",
        "the proposed line would",
        "run parallel to the banks of",
        "",
        "the river .",
    ),
    probe(
        "D",
        "he took a seat",
        "on the opposite side of the",
        "",
        "room .",
    ),
)


def purpose_packets(pages: dict[Display, set[int]], layer: int) -> list[Packet]:
    """Reuse the independent allocation, with four checks suited to this rubric."""
    ordinary = {c.display for c in CHECKS}
    focus = {p.display for p in PROBES}
    if not pages.keys().isdisjoint(focus):
        raise ValueError("Study item is a purpose check")
    packets = []
    for batch in arrange(pages, layer):
        name = "f" + batch.name[1:]
        views = [v for v in batch.views if v not in ordinary]
        for mark in ("P", "D"):
            pool = [c.display for c in PROBES if c.mark == mark]
            pool.sort(key=lambda v, label=name: key("probe", label, identify(v)))
            views.extend(pool[:2])
        views.sort(key=lambda v, label=name: key("focus", label, identify(v)))
        if len({v.context for v in views}) != len(views):
            raise ValueError("Context repeated in a purpose packet")
        packets.append(Packet(name, views))
    seen = Counter(v for p in packets for v in p.views if v not in focus)
    if seen != Counter(pages.keys()):
        raise ValueError("Missing purpose reading")
    return packets


class Study(NamedTuple):
    """Positive offsets are local readings. Negative offsets mark specific pairs."""

    panels: list[Panel]
    changes: Changes
    views: dict[Exposure, Display]
    packets: list[Packet]

    def assignment(self) -> str:
        """Bind the sample, all displays, and their source and stopping decisions."""
        lines = []
        for p in self.panels:
            lines.append("\t".join(map(str, (*p[:4], len(p.cases)))))
            for t in p.cases:
                event = self.changes.get((p.name, t.q.n))
                if event is not None:
                    extra = (
                        "change",
                        p.name,
                        t.q.n,
                        event.offset,
                        *event.pair,
                        event.old.via,
                        event.old.origin,
                        event.new.via,
                        event.new.origin,
                    )
                    lines.append("\t".join(map(str, extra)))
                for method, form in t.forms.items():
                    for offset in (
                        WHOLE,
                        MARKED,
                        REJECTED,
                        *range(SHORT, LIMIT, SHORT),
                    ):
                        view = self.views.get((p.name, t.q.n, method, offset))
                        if view is None:
                            continue
                        row = (
                            p.name,
                            *t.q,
                            t.clean,
                            method,
                            offset,
                            form.answer.stop,
                            identify(view),
                        )
                        lines.append("\t".join(map(str, row)))
        return "\n".join(lines) + "\n"

    def digest(self) -> str:
        """Detect changes to any exposure on replay."""
        return sha256(self.assignment().encode()).hexdigest()


def local(vocab: Vocabulary, form: Form, offset: int) -> Display:
    """Let independent readers judge the joint with the changed passage."""
    words, stop = form.answer
    prompt = extend(form.given, words[:offset])
    return display(vocab, prompt, Answer(words[offset:], stop))


def prepare(panels: list[Panel], base: Path, split: str, changes: Changes) -> Study:
    """Check source passages and distribute every unique display exactly twice."""
    vocab = Vocabulary(base, split)
    views = {}
    author = {}
    main: dict[Display, set[int]] = defaultdict(set)
    focus: dict[Display, set[int]] = defaultdict(set)
    for p in panels:
        for t in p.cases:
            q = t.q
            for name, form in t.forms.items():
                view = display(vocab, *form)
                views[(p.name, q.n, name, WHOLE)] = view
                main[view].add(q.page)
                pair = first_pair(form.answer.words)
                if pair is not None:
                    tagged = marked(view, pair)
                    views[(p.name, q.n, name, MARKED)] = tagged
                    focus[tagged].add(q.page)
                if name == "author":
                    # Verify both views expected by the original source checker.
                    # The short one is never sent for reading.
                    author[(p.name, q.n, name, LIMIT)] = view
                    author[(p.name, q.n, name, SHORT)] = display(
                        vocab, form.given, form.answer.at(SHORT)
                    )
            if "signed" in t.forms and t.forms["signed"] != t.forms[ORIGINAL]:
                event = changes[(p.name, q.n)]
                original = views[(p.name, q.n, ORIGINAL, WHOLE)]
                trigger = marked(original, event.pair)
                views[(p.name, q.n, ORIGINAL, REJECTED)] = trigger
                focus[trigger].add(q.page)
                offset = event.offset
                for name in (ORIGINAL, "signed"):
                    view = local(vocab, t.forms[name], offset)
                    views[(p.name, q.n, name, offset)] = view
                    main[view].add(q.page)
    verify_context(Book(panels, author, []), base / "links", split)
    packets = [
        *arrange(main, 0),
        *arrange(main, 1),
        *purpose_packets(focus, 2),
        *purpose_packets(focus, 3),
    ]
    return Study(panels, changes, views, packets)
