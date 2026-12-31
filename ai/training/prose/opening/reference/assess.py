"""Join fixed context comparisons to earlier continuations and withheld answers."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.opening.compare import trim
from ai.training.prose.opening.ledger import Text, numbers
from ai.training.prose.opening.reference.counts import Group, Label
from ai.training.prose.opening.reference.events import WORK
from ai.training.prose.opening.reference.questions import Three, Use
from ai.training.prose.opening.reference.run import VIEWS

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.opening.ledger import Tokens
    from ai.training.prose.opening.reference.counts import Decisions, Replies

type Answers = dict[str, int]
type Case = tuple[Three, Answers, Label | None]
NAMES = ("signed", "reversed", "far", "once")
ASSIGN = "panel rule n pages aa ab at ba bb bt points_x2 tie_a_hits up down"
WRITING = "panel rule n n6 pages first six through change1 win1 lose1 up1 down1 change6 win6 lose6 up6 down6"


def addresses(row: str) -> Three:
    """Each selected question consists of just three distinct row and token pairs."""
    r, i, s, j, t, k = map(int, row.split())
    if not r < s < t:
        raise ValueError("Expected three paragraphs in order")
    return Three(Use(r, i), Use(s, j), Use(t, k))


def observations(folder: Path, view: str) -> Iterator[Case]:
    """Use strict positional joins and recheck the signed fraction comparisons."""
    questions = "linked" if view == "both" else view
    labels = None
    if view != "plain":
        labels = [
            Label._make(map(int, line.split()))
            for line in (folder / "labels").read_text(encoding="ascii").splitlines()
        ]
    n = 0
    with (
        (folder / questions).open(encoding="ascii") as q,
        (folder / f"{view}.answers").open(encoding="ascii") as rows,
    ):
        header = next(rows).split()
        for i, (step, reply) in enumerate(zip(q, rows, strict=True)):
            t = addresses(step)
            decision = dict(zip(header, map(int, reply.split()), strict=True))
            n += 1
            yield t, decision, labels[i] if labels is not None else None
    if labels is not None and n != len(labels):
        raise ValueError("Unmatched editorial labels")


def preference(a: int, b: int) -> int:
    """Prefer A on a larger first score and B on a larger second score."""
    return int(b > a) - int(a > b)


def roles(d: Answers) -> Decisions:
    """Read literal, positional and two-pass tie decisions without an answer key."""
    choices = {"a": -1, "b": 1, "cues": d["cues"]}
    for name in ("near", "run", "same"):
        choices[name] = preference(d[f"{name}_a"], d[f"{name}_b"])
    for name in NAMES:
        a = d[f"{name}_a"]
        b = d[f"{name}_b"]
        c = d[f"{name}_c"]
        ac = d[f"{name}_ac"]
        bc = d[f"{name}_bc"]
        sign = preference(ac * max(1, b + c - bc), bc * max(1, a + c - ac))
        if sign != d[name]:
            raise ValueError("Invalid assignment ratio")
        choices[name] = sign
    choices["common"] = preference(d["signed_ac"], d["signed_bc"])
    for item in ("b", "same", "cues", *NAMES):
        choices[f"run_{item}"] = choices["run"] or choices[item]
    return choices


def panels(d: Answers, label: Label | None) -> Iterator[str]:
    """Expose the conditions where literal repeats or immediate matches cannot help."""
    yield "all"
    if d["run_a"] == d["run_b"]:
        yield "equal_run"
    if d["run_a"] == d["run_b"] and d["signed"]:
        yield "broken_tie"
    if all(d[f"signed_{item}"] for item in ("a", "b", "c")):
        yield "alternatives"
        if min(d[f"signed_n_{item}"] for item in ("a", "b", "c")) >= 2:
            yield "multiple"
    if d["signed_ac"] or d["signed_bc"]:
        yield "intersection"
    yield from direct_panels(d, label)


def direct_panels(d: Answers, label: Label | None) -> Iterator[str]:
    """Check agreement on other columns and exclude the account by display text."""
    separate = not d["cue_ac"] and not d["cue_bc"]
    hard = d["observed"] and not d["near_a"] and not d["near_b"]
    if hard:
        yield "different_neighbors"
    if separate:
        yield "no_shared_cue"
        if hard:
            yield "different_and_separate"
        if not d["same_a"] and not d["same_b"]:
            yield "no_signed_or_cue"
        if d["cues_a"] and d["cues_b"] and d["cues_c"]:
            yield "disjoint_cues"
            if not d["same_a"] and not d["same_b"]:
                yield "no_signed_and_disjoint"
            if hard:
                yield "different_and_disjoint"
    if label:
        if not label.shared:
            yield "different_display"
            if separate and hard:
                yield "different_display_and_separate"
        if label.width_a == label.width_b == label.width_c == 1:
            yield "single_display_word"
        if label.width_c > 1:
            yield "inside_display"


class Scores:
    """Only this layer maps the hidden continuations and literal comparison."""

    def __init__(self, split: str) -> None:
        """Load the paragraph text and official literal and exposure controls."""
        base = ROOT / "prose"
        self.data = Text(base / split)
        self.articles = numbers(base / split / "pages")
        self.clear = numbers(base / "overlap" / f"{split}.rows")
        self.one = numbers(base / "literal" / f"{split}.one")
        self.training = Text(ROOT / "links" / "index")
        self.vocabulary = (base / "train" / "letters").stat().st_size

    def answer(self, u: Use) -> Tokens:
        """Read through six real positions or the first End."""
        p = self.data.starts[u.row] + u.at
        return trim(tuple(self.data.text[p + 1 : p + 7]))

    def literal(self, c: Use) -> Tokens:
        """Get an independent whole answer or an abstention."""
        i = self.data.starts[c.row] + c.at - c.row - 2
        p = self.one[8 * i + 3]
        return trim(tuple(self.training.text[p + 1 : p + 7])) if p else ()

    def replies(self, t: Three, choices: Decisions, label: Label | None) -> Replies:
        """Apply each sealed choice to the corresponding earlier continuation."""
        a, b = self.answer(t.a), self.answer(t.b)
        out = {name: b if pick > 0 else a for name, pick in choices.items()}
        out["one"] = self.literal(t.c)
        if label:
            out["editor"] = b if label.second else a
        return out

    def exposure(self, t: Three) -> Iterator[str]:
        """Mark exposure only after the decisions have been sealed."""
        if all(not any(self.clear[2 * u.row : 2 * u.row + 2]) for u in t):
            yield "clear"
        if self.data.text[self.data.starts[t.c.row] + t.c.at] >= self.vocabulary:
            yield "unknown_x"


def summarize(scores: Scores, folder: Path, view: str) -> None:
    """Keep the two-sided task entirely separate from continuation scoring."""
    prev = -1
    groups: dict[str, Group] = defaultdict(Group)
    for t, d, label in observations(folder, view):
        choices = roles(d)
        page = scores.articles[t.c.row]
        if page != scores.articles[t.a.row] or page < prev:
            raise ValueError("Broken page group")
        tags = [*panels(d, label), *scores.exposure(t)]
        if prev != page:
            tags.append("first_page")
            prev = page
        if label:
            for name in tags:
                groups[name].assign(page, label, choices)
        if view != "both":
            written = scores.replies(t, choices, label)
            if written["a"][:1] != written["b"][:1]:
                tags.append("competing_first")
            if written["a"] != written["b"]:
                tags.append("competing_reply")
            truth = scores.answer(t.c)
            for name in tags:
                groups[name].compose(page, truth, written)
    if view != "plain":
        report(groups, folder / f"{view}.editorial", writing=False)
    if view != "both":
        report(groups, folder / f"{view}.writing", writing=True)


def report(groups: dict[str, Group], path: Path, *, writing: bool) -> None:
    """Write compact per-group counters suitable for independent comparison."""
    with path.open("w", encoding="ascii") as out:
        print(WRITING if writing else ASSIGN, file=out)
        for name, group in sorted(groups.items()):
            group.report(name, out, writing=writing)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    args = parser.parse_args()
    source = Scores(args.split)
    for name in VIEWS:
        summarize(source, WORK / args.split, name)
