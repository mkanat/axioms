"""Explain a marked construction using the independently reconstructed writer."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.meaning.assign import Evidence
from ai.training.revisions.meaning.evidence import Arc, Pathway
from ai.training.revisions.meaning.requests import numbers, paths
from ai.training.revisions.meaning.suggest import RULES, Prompt
from ai.training.revisions.meaning.verify import replay

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator
    from pathlib import Path


class Decision(NamedTuple):
    """Associate a single prompt with the original observations and replies."""

    x: int
    frame: replay.Frame
    pool: replay.Partners
    answers: dict[str, int]


def offsets(columns: set[int]) -> str:
    """Display the signed positions from a single observation."""
    labels = ("-2", "-1", "+1", "+2")
    return ",".join(labels[i] for i in sorted(columns)) or "none"


def detail(events: list[replay.Event], frame: replay.Frame, rule: str) -> str:
    """Report a witness attaining the best agreement for one direct choice."""
    hits = [
        replay.match(frame, event)
        for event in events
        if rule != "aligned" or event.forward
    ]
    support = replay.Support(hits)
    if rule == "common":
        m, n, _ = support.full
        return (
            f"page count {support.total}, first training window {-support.first[0]}"
            f", best signed agreement {m} on {n}/{support.total} pages"
        )
    index = int(rule == "near")
    score, pages, total = support.close if index else support.full
    best = min(
        (h for h in hits if h.counts[index] == score), key=lambda h: h.event.line
    )
    direction = "X to Y" if best.event.forward else "Y to X"
    shared = best.positions & {1, 2} if index else best.positions
    return (
        f"best signed agreement {score} on {pages}/{total} pages"
        f", e.g. page {best.event.page} ({direction}, {offsets(shared)})"
    )


def intermediate(data: Evidence, d: Decision, y: int) -> str:
    """Name one intermediary and describe the ordinary page evidence separately."""
    table = data.lookup
    row = table.by_id(d.x, y)
    if not isinstance(row, Pathway):
        raise TypeError("Missing intermediate")
    left = table.by_id(d.x, row.via)
    right = table.by_id(row.via, y)
    if not isinstance(left, Arc) or not isinstance(right, Arc):
        raise TypeError("Missing support for intermediate")
    path = (
        f"intermediary count {row.count}, forward chain count {row.chain}"
        f", strongest link through [{table.names[row.via]}] ({left.pages} and {right.pages} pages)"
    )
    visits = data.visits(y)
    candidates = {
        page: {i for i, t in enumerate(d.frame) if t and t == outer[i]}
        for page, outer in visits.items()
    }
    if not any(candidates.values()):
        return f"{path}, no ordinary position matched"
    best = min(candidates, key=lambda p: (-len(candidates[p]), p))
    return f"{path}, ordinary use on page {best} matches {offsets(candidates[best])}"


def explain(data: Evidence, prompt: Prompt, decision: Decision) -> Iterator[str]:
    """Show all six choices as in the construction demo, including abstentions."""
    yield prompt.render(prompt.term)
    yield (
        f"{len(decision.pool.direct)} observed alternatives, "
        f"{len(decision.pool.indirect)} indirect alternatives"
    )
    for rule in RULES:
        choice = decision.answers[rule]
        if not choice:
            yield f"  {rule:12} abstain"
            continue
        yield f"  {rule:12} {prompt.render(data.lookup.names[choice])}"
        if choice in decision.pool.direct:
            row = detail(decision.pool.direct[choice], decision.frame, rule)
        else:
            row = intermediate(data, decision, choice)
        yield f"    {row}"


def answer(
    question: str,
    exchanges: dict[int, bytearray],
    pathways: dict[int, bytearray],
    visits: Callable[[int], replay.Visit],
) -> Decision:
    """Run the existing independent writer from the same five visible integers."""
    x, *sides = map(int, question.split())
    pool = replay.partners(x, exchanges[x], pathways[x])
    response = replay.write(tuple(sides), pool, visits)
    answers = dict(zip(replay.HEADER.split()[1:], response, strict=True))
    return Decision(x, tuple(sides), pool, answers)


def run(folder: Path, prompts: list[Prompt]) -> Iterator[str]:
    """Load only the exchange observations and indirect proposals for requested terms."""
    data = Evidence(folder)
    symbols = numbers(folder / "forms")
    centers = data.lookup.ids
    visible = [p.question(centers, symbols) for p in prompts]
    del symbols
    wanted = {int(q.split()[0]) for q in visible}
    exchanges = replay.select(folder / "edits", replay.EDIT, wanted)
    pathways = replay.select(folder / "pathways", replay.PATHWAY, wanted)
    with (
        (folder / "ranges").open("rb") as ranges,
        (folder / "samples").open("rb") as sample,
    ):
        visits = replay.ordinary(ranges, sample)
        for item, question in zip(prompts, visible, strict=True):
            yield from explain(
                data, item, answer(question, exchanges, pathways, visits)
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "text", nargs="+", help="Mark one term in each prompt with brackets."
    )
    parser.add_argument(
        "--pilot", action="store_true", help="use the small development rehearsal"
    )
    a = parser.parse_args()
    _, training = paths("pilot" if a.pilot else "dev")
    for line in run(training, list(map(Prompt.parse, a.text))):
        print(line)
