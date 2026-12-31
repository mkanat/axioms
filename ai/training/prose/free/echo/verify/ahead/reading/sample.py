"""Keep the earlier assignment for identical displays and conceal all new writers."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.free.echo.reading.changes import switches
from ai.training.prose.free.echo.reading.design import design, shift
from ai.training.prose.free.echo.reading.packets import Study, display, local, prepare
from ai.training.prose.free.reading.design import Form, Panel, Trial, key, replies
from ai.training.prose.free.reading.material import Vocabulary
from ai.training.prose.free.reading.packets import arrange, identify
from ai.training.prose.free.sample import GROUPS
from ai.training.prose.run import home

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.free.reading.checks import Display
    from ai.training.prose.free.reading.packets import Exposure


class Comparison(NamedTuple):
    """Earlier exposure, all required exposure and additional packets."""

    previous: Study
    selected: Study
    fresh: Study

    def hashes(self) -> str:
        """Bind all three method assignments to their exact displayed strings."""
        return "".join(study.digest() + "\n" for study in self)


def select(folder: Path, group: str, old: Panel) -> Panel:
    """Require the same original opening, answer and author's display for each case."""
    cases = []
    previous = {t.q: t for t in old.cases}
    seen = set()
    for q, answers in replies(folder, ("combined6", "hold", "ahead")):
        if q in previous:
            seen.add(q)
            if previous[q].forms["combined6"].answer != answers["combined6"]:
                raise ValueError("Different original")
        if answers["hold"] == answers["ahead"]:
            continue
        t = previous[q]
        forms = {"author": t.forms["author"]}
        for tag in ("hold", "ahead"):
            forms[tag] = Form(forms["author"].given, answers[tag])
        cases.append(Trial(q, forms, t.clean))
    if seen != previous.keys():
        raise ValueError("A previous repeat is missing")
    return Panel(group, old.available, len(previous), len(cases), cases)


def additional(previous: Study, selected: Study) -> Study:
    """Read only new displays and an independently determined overlap check."""
    old = {d for k, d in previous.views.items() if k[-1] >= 0}
    views: dict[Exposure, Display] = {}
    pages: dict[Display, set[int]] = defaultdict(set)
    address = {(p.name, t.q.n): t.q.page for p in selected.panels for t in p.cases}
    for row, v in selected.views.items():
        if v not in old or key("ahead.repeat", identify(v))[0] < 32:
            views[row] = v
            pages[v].add(address[row[:2]])
    packets = [*arrange(pages, 0), *arrange(pages, 1)] if pages else []
    return Study(selected.panels, {}, views, packets)


def folder(part: str) -> Path:
    """Locate the private grade files under the matching issuance."""
    base = home(pilot=part == "pilot")
    return base / "prose" / "free" / "echo" / "verify" / "ahead" / part / "reading"


def setup(part: str) -> Comparison:
    """Regenerate contexts without opening any grades."""
    pilot = part == "pilot"
    base = home(pilot=pilot)
    split = "dev" if pilot else part
    path = base / "prose" / "free" / "echo"
    panels = design(base, split, pilot=pilot)
    previous = prepare(panels, base, split, switches(path / split, panels))
    vocab = Vocabulary(base, split)
    old = {p.name: p for p in panels}
    selected = []
    views = {}
    for group in GROUPS:
        subset = select(folder(part).parent / group, group, old[group + ".repeat"])
        selected.append(subset)
        for t in subset.cases:
            offset = shift(t.forms["hold"].answer, t.forms["ahead"].answer)
            for tag, form in t.forms.items():
                d = display(vocab, *form)
                views[(group, t.q.n, tag, 0)] = d
                if tag != "author":
                    views[(group, t.q.n, tag, offset)] = local(vocab, form, offset)
                elif d != previous.views[(group + ".repeat", t.q.n, tag, 0)]:
                    raise ValueError("Different author display")
    wanted = Study(selected, {}, views, [])
    return Comparison(previous, wanted, additional(previous, wanted))
