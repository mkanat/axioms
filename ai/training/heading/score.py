"""Score fixed proposals and distinguish missing sections from unknown lines."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.heading.openings import sample
from ai.training.heading.predict import body
from ai.training.heading.validation import WORK
from ai.training.heading.writer import RETURN, START, Writer

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.heading.openings import Trial
    from ai.training.heading.predict import Proposals

HEADS = (
    "stock",
    "ordinal",
    "lead",
    "prior",
    "reverse",
    "inferred",
    "linked",
    "lower",
    "higher",
    "rotate",
)


def records(writer: Writer, split: str) -> Iterator[tuple[Trial, Proposals]]:
    """Check page, ordinal, cue and all first-paragraph positions before scoring."""
    with (WORK / f"{split}.jsonl").open(encoding="utf-8") as predictions:
        for line, t in zip(predictions, sample(writer, split, audit=True), strict=True):
            page, cut, opening, predicted = json.loads(line)
            if (page, cut, *map(tuple, opening[:2]), *opening[2:]) != (
                t.page,
                t.cut,
                *t.prompt,
            ):
                raise ValueError("Different prompt")
            yield t, predicted


def collective(h: str, actual: str, guess: Proposals) -> dict[str, int]:
    """Compare selecting a heading in isolation with selecting the two positions together."""
    result = {}
    for name in ("plain", "moved"):
        result[name + "_head"] = int(guess[name + "_head"] == h)
        result[name + "_rest"] = int(guess[name + "_rest"] == actual)
        result[name + "_held"] = int(guess[name + "_held"] == actual)
        result[name + "_joint"] = int(
            guess[name + "_head"] == h and guess[name + "_rest"] == actual
        )
        result[name + "_fixed"] = int(
            guess["linked"] == h and guess[name + "_held"] == actual
        )
        result[name + "_blank"] = int(not guess[name + "_rest"])
    return result


def accuracy(w: Writer, t: Trial, guess: Proposals) -> dict[str, int]:
    """Compare exact choices and earlier positions, including a supplied heading."""
    outcome = t.outcome
    h = outcome.line
    predicted = guess["linked"]
    more = bool(h)
    result: dict[str, int] = {
        "n": 1,
        "alive": int(more),
        "end": int((guess["end"] == "continue") == more),
        "end_prior": int((guess["end_prior"] == "continue") == more),
        "end_position": int((guess["end_position"] == "continue") == more),
        "joint": int(
            (guess["end"] == "end")
            if not more
            else (predicted == h and guess["end"] == "continue")
        ),
        "offered": int(guess["end"] == "continue"),
        "raw": int(bool(predicted) and predicted == outcome.immediate),
        "onward": int(bool(outcome.immediate)),
    }
    for name in ("direct_stop", "together_stop"):
        result[name] = int(guess[name] == (h or "<END>"))
        result[name + "_said"] = int(guess[name] != "<END>")
        result[name + "_hit"] = int(bool(h) and guess[name] == h)
    if not h:
        return result
    result.update(collective(h, " ".join(outcome.after[:3]), guess))
    for key in HEADS:
        result[key] = int(guess[key] == h)
    result["possible"] = int(h in w.codes)
    result["passed"] = int(predicted == h and guess["end"] == "continue")
    result["offered_alive"] = int(guess["end"] == "continue")
    result["blank"] = int(not predicted)
    result["immediate"] = int(outcome.gap == 1)
    result["exactly_next"] = int(outcome.gap == 1 and predicted == h)
    result["the_same"] = int(guess["prior"] == predicted)
    actual = outcome.after
    answers = {
        "one": actual[0],
        "move": actual[0],
        "three": " ".join(actual[:3]),
        "triple": " ".join(actual[:3]),
    }
    known = w.codes.get(h)
    for mode in ("stock", "prior", "new"):
        for kind, expected in answers.items():
            key = mode + "_" + kind
            result[key] = int(guess[key] == expected)
    if known:
        given = body(w, t.prompt, w.align(RETURN, known, t.prompt.cues))
    else:
        given = body(w, t.prompt, w.direct(t.prompt))
    for kind, expected in answers.items():
        result["given_" + kind] = int(given[kind] == expected)
        result["prior_both_" + kind] = int(
            predicted == h and guess["prior_" + kind] == expected
        )
        result["both_" + kind] = int(
            predicted == h and guess["new_" + kind] == expected
        )
    result["copy_one"] = int(t.prompt.lead[:1] == actual[:1])
    result["copy_three"] = int(t.prompt.lead[:3] == actual[:3])
    result["prior_in_lead"] = int(
        any(actual[:3] == t.prompt.lead[i : i + 3] for i in range(len(t.prompt.lead)))
    )
    return result


def panels(t: Trial, r: dict[str, int]) -> Iterator[str]:
    """Report conditioning after scoring while retaining the full population."""
    yield "all"
    yield "lead" if not t.prompt.depth else "later"
    if not t.outcome.line:
        return
    if t.prompt.prior and t.prompt.prior != START:
        yield "familiar"
    if t.prompt.prior == 0:
        yield "unknown"
    if t.outcome.line[0].isalpha():
        yield "letter"
    if not t.outcome.repeated_span:
        yield "no_span"
    if not t.outcome.repeated_body:
        yield "fresh"
        if not r["prior_in_lead"]:
            yield "different"
    yield "right" if r["linked"] else "wrong"


CONTRASTS = (
    ("linked", "prior"),
    ("linked", "lead"),
    ("linked", "rotate"),
    ("prior", "reverse"),
    ("new_move", "prior_move"),
    ("new_triple", "prior_triple"),
    ("new_triple", "new_three"),
    ("both_triple", "prior_both_triple"),
    ("moved_joint", "both_triple"),
    ("moved_joint", "moved_fixed"),
)


def tally(split: str) -> None:
    """Count both changes per decision and directions per article."""
    w = Writer()
    tables: dict[str, Counter[str]] = defaultdict(Counter)
    changes: dict[tuple[str, str, str], Counter[int]] = defaultdict(Counter)
    articles: dict[tuple[str, str, str], Counter[str]] = defaultdict(Counter)
    for t, guess in records(w, split):
        r = accuracy(w, t, guess)
        for name in panels(t, r):
            tables[name].update(r)
            if name not in {"lead", "later", "all", "different"} or not t.outcome.line:
                continue
            for a, b in CONTRASTS:
                d = r[a] - r[b]
                changes[(name, a, b)][d] += 1
                articles[(name, a, b)][t.page] += d
    for label, tally in tables.items():
        print(label, dict(tally))
    for (name, a, b), counts in changes.items():
        by_page = Counter((d > 0) - (d < 0) for d in articles[(name, a, b)].values())
        print(name, a, b, "decisions", dict(counts), "pages", dict(by_page))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    tally(parser.parse_args().split)
