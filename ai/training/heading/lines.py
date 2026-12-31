"""Move words inside the whole short line and check actual new spellings."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.heading.feedback import rare
from ai.training.heading.novelty import absent
from ai.training.heading.prepare import learn, rules
from ai.training.heading.score import records
from ai.training.heading.validation import WORK
from ai.training.heading.writer import LINE, ONE, Opening, Writer

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.boundaries.run import Boundary, Span
    from ai.training.heading.openings import Trial
    from ai.training.heading.writer import Words

FORM = ("lead", "edge", "prior", "both")
FOLDER = WORK / "lines"


class Positions(NamedTuple):
    """Use just the visible lead, its measured interval and the known prior line."""

    lead: Words
    interval: Span
    previous: Words

    def read(self, form: str, shift: int = 0) -> str:
        """Shift references cyclically within their own interval for the control."""
        result = []
        for word in form.split():
            if word.startswith("="):
                result.append(word[1:])
                continue
            at = int(word[1:])
            start = 0
            if word.startswith("#"):
                source = self.previous
                stop = len(source)
            elif word.startswith("@"):
                source = self.lead
                stop = len(source)
                if at < 0:
                    start, stop = self.interval
                    at += stop
            else:
                raise ValueError("Unknown movement")
            if not start <= at < stop:
                return ""
            result.append(source[start + (at - start + shift) % (stop - start)])
        return " ".join(result)


class Line(NamedTuple):
    """Keep the form and the result of moving each pointer one position."""

    form: str
    answer: str
    shifted: str


def write(split: str, marker: Boundary) -> None:
    """Read only the frozen forward prompts and keep the literal proposal intact."""
    w = Writer(FOLDER)
    with (
        (WORK / f"{split}.jsonl").open(encoding="utf-8") as src,
        (FOLDER / f"{split}.jsonl").open("w", encoding="utf-8") as out,
    ):
        for line in src:
            page, cut, q, g = json.loads(line)
            prompt = Opening(tuple(q[0]), tuple(q[1]), q[2], q[3])
            replies = predict(w, prompt, marker)
            if replies["literal"].answer != g["linked"]:
                raise ValueError("Different literal prediction")
            out.write(
                json.dumps(
                    [page, cut, replies], ensure_ascii=False, separators=(",", ":")
                )
                + "\n"
            )


def predict(w: Writer, q: Opening, marker: Boundary) -> dict[str, Line]:
    """Use the same eligibility and modal-share rule with four altered alphabets."""
    old = tuple(w.heads[q.prior].split())
    positions = Positions(q.lead, rules(marker, q.lead)["edge"].span, old)
    x = w.direct(q)
    winner = x.choose(LINE)
    spelling = w.heads[winner.code]
    options = {"literal": Line("", spelling, spelling)}
    choice = "literal"
    for i, mode in enumerate(FORM):
        vote = x.choose(ONE + i)
        form = w.body[i][vote.code]
        options[mode] = Line(form, positions.read(form), positions.read(form, 1))
        if vote.rank() > winner.rank():
            winner, choice = vote, mode
    options["competition"] = options[choice]
    return options


class New(NamedTuple):
    """Distinguish copied short paragraphs from new arrangements of old words."""

    page: str
    cut: int
    mode: str
    line: str
    copied: bool
    all_old: bool
    fresh: bool


def novelty(w: Writer, t: Trial, mode: str) -> New:
    """Read visible words after verifying an exact match absent from training pairs."""
    prior = w.heads[t.prompt.prior].casefold().split()
    lead = [s.casefold() for s in t.prompt.lead]
    line = t.outcome.line.casefold()
    words = line.split()
    copied = any(
        words == source[i : i + len(words)]
        for source in (lead, prior)
        for i in range(len(source))
    )
    return New(
        t.page,
        t.cut,
        mode,
        line,
        copied,
        set(words) <= set(lead + prior),
        not t.outcome.repeated_span,
    )


def cases(w: Writer, split: str) -> Iterator[tuple[Trial, dict[str, Line]]]:
    """Check the identity of the opening before evaluating the whole paragraph."""
    with (FOLDER / f"{split}.jsonl").open(encoding="utf-8") as lines:
        for row, (t, _) in zip(lines, records(w, split), strict=True):
            page, cut, replies = json.loads(row)
            if (page, cut) != (t.page, t.cut):
                raise ValueError("Misaligned prompts")
            if t.outcome.line:
                yield t, {key: Line(*v) for key, v in replies.items()}


def tally(split: str) -> list[New]:
    """Keep the whole denominator and partition by support of the actual spelling."""
    w = Writer()
    seen = rare(w, split)
    totals: dict[str, Counter[str]] = defaultdict(Counter)
    result = []
    groups: Counter[str] = Counter()
    for t, replies in cases(w, split):
        h = t.outcome.line
        exposure = "known" if h in w.codes else "rare" if h in seen else "absent"
        groups[exposure] += 1
        for method, p in replies.items():
            r = totals[method]
            correct = p.answer == h
            r["n"] += 1
            r["exact"] += correct
            r["shifted"] += p.shifted == h
            r["blank"] += not p.answer
            r["outside"] += bool(p.answer) and p.answer not in w.codes
            r["changed"] += p.answer != replies["literal"].answer
            r[exposure] += correct
            if correct and exposure == "absent":
                result.append(novelty(w, t, method))
    print("true", dict(groups))
    for key, table in totals.items():
        print(key, dict(table))
    return result


def check(split: str) -> None:
    """Look for each successful new line anywhere inside any training paragraph."""
    items = tally(split)
    missing = absent({s.line for s in items}) if items else set()
    counts: dict[str, Counter[str]] = defaultdict(Counter)
    with (FOLDER / f"{split}.new.tsv").open("w", encoding="utf-8") as out:
        for s in items:
            table = counts[s.mode]
            table["new"] += 1
            table["copied"] += s.copied
            table["only_prompt"] += s.all_old
            table["absent"] += s.line in missing
            table["noncopy"] += s.line in missing and not s.copied
            table["strict"] += s.line in missing and not s.all_old and s.fresh
            out.write("\t".join(map(str, (*s, s.line in missing))) + "\n")
    for method, entry in counts.items():
        print(method, dict(entry))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    write(args.split, learn())
    check(args.split)
