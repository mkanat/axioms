"""Recheck which origin helps after restricting movement to the same interval."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.heading.edges import apply
from ai.training.heading.prepare import learn, rules
from ai.training.heading.score import records
from ai.training.heading.validation import WORK
from ai.training.heading.writer import LINE, MOVE_THREE, Opening, Writer

if TYPE_CHECKING:
    from ai.training.boundaries.run import Boundary
    from ai.training.heading.prepare import Placement


def alternatives(w: Writer, q: Opening, place: Placement) -> dict[str, list[str]]:
    """Hold the same heading, then allow the full Collection to compete."""
    x = w.direct(q)
    h = x.choose(LINE)
    other = x.simultaneous(MOVE_THREE)
    origin = w.returned(h.code, q, x)
    choices = {
        "before": (h.code, x.choose(MOVE_THREE).code),
        "after": (h.code, origin.choose(MOVE_THREE).code),
        "held": (h.code, x.find(h.cue)[22]),
        "both": (other.code, x.find(other.cue)[25]),
    }
    return {
        key: [w.heads[heading], apply(w.body[3][code], q.lead, place)]
        for key, (heading, code) in choices.items()
    }


def write(split: str, mode: str, marker: Boundary) -> None:
    """Use only the first-pass prompts and reproduce the existing edge proposal."""
    w = Writer(WORK / mode)
    with (
        (WORK / f"{split}.jsonl").open(encoding="utf-8") as source,
        (WORK / mode / f"{split}.jsonl").open(encoding="utf-8") as controls,
        (WORK / mode / f"holding.{split}.jsonl").open("w", encoding="utf-8") as out,
    ):
        for sentence, line in zip(source, controls, strict=True):
            page, cut, q, replies = json.loads(sentence)
            a, b, old = json.loads(line)
            prompt = Opening(tuple(q[0]), tuple(q[1]), q[2], q[3])
            answers = alternatives(w, prompt, rules(marker, prompt.lead)[mode])
            if (page, cut, *answers["after"]) != (
                a,
                b,
                replies["linked"],
                old[mode][1],
            ):
                raise ValueError("Different control answer")
            out.write(json.dumps([page, cut, answers], separators=(",", ":")) + "\n")


def tally(split: str, mode: str) -> None:
    """Check body and joint exact matches under four choices of origin."""
    groups: dict[str, Counter[str]] = defaultdict(Counter)
    with (WORK / mode / f"holding.{split}.jsonl").open(encoding="utf-8") as f:
        for (t, _), row in zip(records(Writer(), split), f, strict=True):
            page, cut, answers = json.loads(row)
            if (page, cut) != (t.page, t.cut):
                raise ValueError("Unequal prompts")
            if not t.outcome.line:
                continue
            marks = {"n": 1}
            for key, (h, b) in answers.items():
                right = h == t.outcome.line
                body = b == " ".join(t.outcome.after[:3])
                marks[key + "_heading"] = int(right)
                marks[key + "_body"] = int(body)
                marks[key + "_joint"] = int(right and body)
                marks[key + "_blank"] = int(not b)
            groups["all"].update(marks)
            if not t.outcome.repeated_span:
                groups["fresh"].update(marks)
            groups["first" if not t.prompt.depth else "later"].update(marks)
    for label, values in groups.items():
        print(mode, label, dict(values), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    opts = parser.parse_args()
    markers = learn()
    for variant in ("start", "edge"):
        write(opts.split, variant, markers)
        tally(opts.split, variant)
