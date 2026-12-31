"""Let the measured form of a short paragraph itself become the next origin."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.heading.feedback import rare
from ai.training.heading.lines import FOLDER, Positions
from ai.training.heading.novelty import absent
from ai.training.heading.prepare import learn, rules
from ai.training.heading.score import records
from ai.training.heading.validation import WORK
from ai.training.heading.writer import LINE, ONE, START, Opening, Writer

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.boundaries.run import Boundary
    from ai.training.heading.openings import Trial
    from ai.training.heading.prepare import Placement
    from ai.training.heading.writer import Words

MODES = ("lead", "edge")


def form(line: str, lead: Words, interval: Placement | None) -> str:
    """Reproduce the training notation for an already visible short line."""
    first, stop = interval.span if interval else (0, len(lead))
    values = []
    for token in line.split():
        if token in lead[first:stop]:
            i = lead.index(token, first, stop)
            values.append("@" + str(i - stop if interval else i))
        else:
            values.append("=" + token)
    return " ".join(values)


class Choice(NamedTuple):
    """Observe both the original spelling and the movable form after this origin."""

    prior: int
    literal: str
    shape: str
    answer: str
    shifted: str


def predict(
    w: Writer, lead: Words, previous: str, k: int, boundary: Boundary
) -> Choice:
    """Find the new origin using only the earlier short line and lead."""
    span = rules(boundary, lead)["edge"] if k else None
    prior = w.codes.get(form(previous, lead, span), 0) if previous else START
    q = Opening(lead, w.origins(lead), prior, int(bool(previous)))
    origin = w.direct(q)
    old = w.body[k][origin.choose(ONE + k).code]
    shape = w.heads[origin.choose(LINE).code]
    p = Positions(lead, rules(boundary, lead)["edge"].span, ())
    return Choice(prior, old, shape, p.read(shape), p.read(shape, 1))


def write(split: str, k: int, boundary: Boundary) -> None:
    """Expose the literal preceding line even if absent from the original inventory."""
    folder = WORK / f"origin{k}"
    w = Writer(folder)
    source = Articles(split)
    page = ""
    rows: list[str] = []
    with (
        (WORK / f"{split}.jsonl").open(encoding="utf-8") as prompts,
        (folder / f"{split}.jsonl").open("w", encoding="utf-8") as out,
    ):
        for row in prompts:
            article, cut, q, _ = json.loads(row)
            if article != page:
                page = article
                rows = source.paragraphs(source.by_id(page))
            earlier = rows[int(cut) - 1] if cut else ""
            reply = predict(w, tuple(q[0]), earlier, k, boundary)
            out.write(
                json.dumps([article, cut, earlier, reply], separators=(",", ":")) + "\n"
            )


def groups(t: Trial, new: Choice, earlier: str) -> Iterator[str]:
    """Separate recognition of new origins from the number of new answers."""
    yield "all"
    if not earlier:
        yield "first"
        return
    yield "later"
    if t.prompt.prior and not new.prior:
        yield "lost"
    if not t.prompt.prior:
        yield "unknown"
        if new.prior:
            yield "recovered"
            if earlier != t.outcome.line and not t.outcome.repeated_span:
                yield "different"


class Exact(NamedTuple):
    """A generated answer absent as a short line from all training pairs."""

    mode: str
    page: str
    cut: int
    line: str
    fresh: bool
    introduced: bool


def observations(
    w: Writer, split: str, k: int
) -> Iterator[tuple[Trial, str, str, str, Choice]]:
    """Verify prompts and both fixed forward controls before scoring."""
    method = MODES[k]
    with (
        (FOLDER / f"{split}.jsonl").open(encoding="utf-8") as forward,
        (WORK / f"origin{k}" / f"{split}.jsonl").open(encoding="utf-8") as rows,
    ):
        for line, answer, (t, g) in zip(forward, rows, records(w, split), strict=True):
            page, cut, old = json.loads(line)
            key, i, earlier, values = json.loads(answer)
            if (page, cut) != (key, i) or (key, i) != (t.page, t.cut):
                raise ValueError("Unequal positions")
            h = t.outcome.line
            choice = Choice(*values)
            if not earlier and (choice.answer, choice.literal) != (
                old[method][1],
                g["linked"],
            ):
                raise ValueError("Changed first proposal")
            if not h:
                continue
            yield t, g["linked"], old[method][1], earlier, choice


def compare(split: str, k: int) -> list[Exact]:
    """Use both choices of origin and both kinds of answer on identical places."""
    w = Writer()
    names = rare(w, split)
    method = MODES[k]
    totals: dict[str, Counter[str]] = defaultdict(Counter)
    results = []
    for t, literal, altered, earlier, choice in observations(w, split, k):
        h = t.outcome.line
        data = {
            "n": 1,
            "original": int(literal == h),
            "answer_only": int(altered == h),
            "origin_only": int(choice.literal == h),
            "both": int(choice.answer == h),
            "shifted": int(choice.shifted == h),
            "outside": int(h not in w.codes and choice.answer == h),
            "new": int(h not in names and h not in w.codes and choice.answer == h),
            "copy": int(h == earlier),
            "blank": int(not choice.answer),
        }
        for label in groups(t, choice, earlier):
            totals[label].update(data)
        if data["new"]:
            visible = " ".join((*t.prompt.lead, earlier)).casefold().split()
            introduced = not set(h.casefold().split()).issubset(visible)
            results.append(
                Exact(
                    method,
                    t.page,
                    t.cut,
                    h.casefold(),
                    not t.outcome.repeated_span,
                    introduced,
                )
            )
    for label, table in totals.items():
        print(method, label, dict(table), flush=True)
    return results


def inspect(split: str) -> None:
    """Keep distinct novel cases across both possible origins."""
    matches = [x for k in range(2) for x in compare(split, k)]
    missing = absent({x.line for x in matches}) if matches else set()
    with (WORK / f"origins.{split}.tsv").open("w", encoding="utf-8") as out:
        for x in matches:
            out.write("\t".join(map(str, (*x, x.line in missing))) + "\n")
    for mode in (*MODES, "union"):
        items = [x for x in matches if mode in {x.mode, "union"}]
        unseen = [x for x in items if x.line in missing]
        strict = [x for x in unseen if x.fresh and x.introduced]
        print(
            mode,
            *(len({(x.page, x.cut) for x in rows}) for rows in (items, unseen, strict)),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    marker = learn()
    for variant in range(2):
        write(args.split, variant, marker)
    inspect(args.split)
