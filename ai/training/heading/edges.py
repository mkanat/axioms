"""Choose the same heading and change only the interval that licenses movement."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from contextlib import ExitStack
from filecmp import cmp
from typing import TYPE_CHECKING, NamedTuple

from ai.training.heading.prepare import VARIANTS, learn, rules
from ai.training.heading.score import records
from ai.training.heading.validation import WORK
from ai.training.heading.writer import (
    LINE,
    MOVE_ONE,
    MOVE_THREE,
    ONE,
    Opening,
    Writer,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.boundaries.run import Boundary
    from ai.training.heading.openings import Trial
    from ai.training.heading.predict import Proposals
    from ai.training.heading.prepare import Placement
    from ai.training.heading.writer import Words

METHODS = ("original", "literal", "prior", *VARIANTS, "changed")


class Text(NamedTuple):
    """One- and three-word openings are selected independently."""

    one: str
    three: str


def apply(form: str, lead: Words, place: Placement) -> str:
    """Reject off-interval movements. A purely literal form works anywhere."""
    first, stop = place.span
    result: list[str] = []
    for word in form.split():
        if word.startswith("="):
            result.append(word[1:])
        elif word.startswith("@"):
            position = int(word[1:])
            if (position < 0) != place.from_end:
                raise ValueError("Wrong origin")
            if place.from_end:
                position += stop
            if not first <= position < stop:
                return ""
            result.append(lead[position])
        else:
            raise ValueError("Unknown movement")
    return " ".join(result)


def render(form: Text, lead: Words, place: Placement) -> Text:
    """Render each opening at the same origin."""
    return Text(*(apply(s, lead, place) for s in form))


def propose(
    w: Writer, p: Opening, h: str, marker: Boundary, mode: str
) -> dict[str, Text]:
    """Match the recorded prompt and verify the unchanged heading before moving."""
    x = w.direct(p)
    code = x.choose(LINE).code
    if h != w.heads[code]:
        raise ValueError("Changed heading")
    after = w.returned(code, p, x)
    forms = Text(
        *(w.body[k - ONE][after.choose(k).code] for k in (MOVE_ONE, MOVE_THREE))
    )
    places = rules(marker, p.lead)
    answers = {mode: render(forms, p.lead, places[mode])}
    if mode == "edge":
        answers["changed"] = render(forms, p.lead, places["two"])
    return answers


def write(split: str, mode: str, marker: Boundary) -> None:
    """Generate a complete file without reading any of the held-out answers."""
    folder = WORK / mode
    for file in ("heads.tsv", "cues.tsv", "body0.tsv", "body1.tsv"):
        if not cmp(WORK / file, folder / file, shallow=False):
            raise ValueError("Incompatible training observations")
    w = Writer(folder)
    with (
        (WORK / f"{split}.jsonl").open(encoding="utf-8") as source,
        (folder / f"{split}.jsonl").open("w", encoding="utf-8") as target,
    ):
        for row in source:
            page, cut, q, g = json.loads(row)
            p = Opening(tuple(q[0]), tuple(q[1]), q[2], q[3])
            answers = propose(w, p, g["linked"], marker, mode)
            target.write(
                json.dumps(
                    [page, cut, answers], ensure_ascii=False, separators=(",", ":")
                )
                + "\n"
            )
    print("wrote", split, mode, flush=True)


def responses(split: str) -> Iterator[tuple[Trial, Proposals, dict[str, Text]]]:
    """Attach one answer per position from each alternative writer."""
    with ExitStack() as stack:
        files = [
            stack.enter_context((WORK / v / f"{split}.jsonl").open(encoding="utf-8"))
            for v in VARIANTS
        ]
        for t, g in records(Writer(), split):
            texts = {
                "original": Text(g["new_move"], g["new_triple"]),
                "literal": Text(g["new_one"], g["new_three"]),
                "prior": Text(g["prior_move"], g["prior_triple"]),
            }
            for stream in files:
                page, cut, answers = json.loads(next(stream))
                if (page, cut) != (t.page, t.cut):
                    raise ValueError("Different prompt")
                texts.update({method: Text(*a) for method, a in answers.items()})
            if set(texts) != set(METHODS):
                raise ValueError("Missing alternative")
            yield t, g, texts
        if any(s.read(1) for s in files):
            raise ValueError("Too many answers")


def panels(t: Trial, marker: Boundary) -> Iterator[str]:
    """Distinguish opportunities for a different alignment."""
    yield "all"
    yield "first" if not t.prompt.depth else "later"
    if not t.outcome.repeated_span:
        yield "fresh"
    r = rules(marker, t.prompt.lead)["edge"].span
    if r.end == 0:
        yield "absent"
    elif r.end - r.start == 2:
        yield "two"
    else:
        yield "different"


def tally(split: str, marker: Boundary) -> None:
    """Count all true continuations, including abstentions and wrong headings."""
    counts: dict[str, Counter[str]] = defaultdict(Counter)
    differences: dict[str, Counter[str]] = defaultdict(Counter)
    for t, g, replies in responses(split):
        h = t.outcome.line
        if not h:
            continue
        right = g["linked"] == h
        truth = Text(t.outcome.after[0], " ".join(t.outcome.after[:3]))
        exact = replies["edge"].three == truth.three
        for label in panels(t, marker):
            table = counts[label]
            table["n"] += 1
            for method, a in replies.items():
                hit = a.three == truth.three
                table[method + "_one"] += a.one == truth.one
                table[method + "_three"] += hit
                table[method + "_both"] += right and hit
                table[method + "_abstain"] += not a.three
                table[method + "_differs"] += a.three != replies["edge"].three
                table[method + "_wins"] += hit and not exact
                table[method + "_losses"] += exact and not hit
                if label == "all":
                    differences[method][t.page] += int(hit) - int(exact)
    for label, table in counts.items():
        print(label, dict(table))
    for method, data in differences.items():
        print(method, "pages", dict(Counter((n > 0) - (n < 0) for n in data.values())))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--skip-writing", action="store_true")
    options = parser.parse_args()
    markers = learn()
    if not options.skip_writing:
        for approach in VARIANTS:
            write(options.split, approach, markers)
    tally(options.split, markers)
