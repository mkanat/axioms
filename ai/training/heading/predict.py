"""Generate all proposals without exposing the rest of the article to the writer."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import number
from ai.training.heading.openings import sample
from ai.training.heading.validation import WORK
from ai.training.heading.writer import (
    DIRECT,
    END,
    LATER,
    LINE,
    MOVE_ONE,
    MOVE_THREE,
    ONE,
    ORDINAL,
    RESTRICTED,
    REVERSED,
    START,
    THREE,
    Opening,
    Writer,
    best,
    compete,
    decide,
)

if TYPE_CHECKING:
    from ai.training.heading.writer import Aligned

type Inputs = list[tuple[str, int, Opening]]
type Proposals = dict[str, str]


def rotate(items: Inputs) -> dict[int, int]:
    """Move lead cues between openings with the same prior column and depth."""
    groups: dict[tuple[int, int], list[int]] = defaultdict(list)
    for i, (_, _, p) in enumerate(items):
        groups[(p.prior, p.depth)].append(i)
    output = {}
    for group in groups.values():
        group.sort(key=lambda j: number(f"{items[j][0]}/{items[j][1]}"))
        output.update(dict(zip(group, [*group[1:], group[0]], strict=True)))
    return output


def body(w: Writer, prompt: Opening, origin: Aligned) -> Proposals:
    """Keep the one- and three-word openings as separate proposals."""
    systems = {"one": ONE, "three": THREE, "move": MOVE_ONE, "triple": MOVE_THREE}
    return {
        key: w.phrase(kind, origin.choose(kind), prompt.lead)
        for key, kind in systems.items()
    }


def additional(w: Writer, prompt: Opening, x: Aligned) -> Proposals:
    """Compare entire Collections and explicit End in the same column."""
    result = {}
    for name, action in (
        ("direct_stop", compete(x.base)),
        ("together_stop", x.compete()),
    ):
        result[name] = "<END>" if action.code == END else w.heads[action.code]
    for name, kind in (("plain", THREE), ("moved", MOVE_THREE)):
        joined = w.collection(prompt, x, kind, hold=False)
        result[name + "_head"] = joined.heading
        result[name + "_rest"] = joined.body
        result[name + "_held"] = w.collection(prompt, x, kind, hold=True).body
    return result


def actions(w: Writer, prompt: Opening, changed: Opening) -> Proposals:
    """Predict the same position from different combinations of visible origins."""
    x = w.direct(prompt)
    stock = w.align(DIRECT, LATER if prompt.depth else START, prompt.cues)
    ordinal = w.align(ORDINAL, min(8, prompt.depth)) if prompt.depth else stock
    winner = x.choose(LINE)
    direct = best(x.base, LINE)
    reverse = best(x.base, REVERSED)
    headings = {
        "stock": best(stock.base, LINE),
        "ordinal": best(ordinal.base, LINE),
        "lead": stock.choose(LINE),
        "prior": direct,
        "reverse": reverse if reverse.code else best(stock.base, LINE),
        "inferred": x.choose(RESTRICTED),
        "linked": winner,
        "lower": x.choose(LINE, 4),
        "higher": x.choose(LINE, 64),
        "rotate": w.direct(changed).choose(LINE),
    }
    result = {k: w.heads[v.code] for k, v in headings.items()}
    result.update(additional(w, prompt, x))
    for key, mark in (
        ("end_prior", decide(x.base)),
        ("end_position", decide(ordinal.base)),
        ("end", x.stop()),
    ):
        result[key] = "end" if mark.code == END else "continue"
    origins = {
        "prior": x,
        "stock": stock,
        "new": w.returned(winner.code, prompt, x),
    }
    for name, origin in origins.items():
        result.update(
            {
                name + "_" + key: phrase
                for key, phrase in body(w, prompt, origin).items()
            }
        )
    return result


def write(w: Writer, split: str) -> None:
    """Freeze the answers in order to score the entire file later."""
    inputs = [(t.page, t.cut, t.prompt) for t in sample(w, split)]
    order = rotate(inputs)
    print(
        split,
        len(inputs),
        "prefixes",
        sum(i == j for i, j in order.items()),
        "fixed",
        flush=True,
    )
    with (WORK / f"{split}.jsonl").open("w", encoding="utf-8") as output:
        for i, (page, cut, p) in enumerate(inputs):
            other = inputs[order[i]][2]
            if p.prior != other.prior or p.depth != other.depth:
                raise ValueError("Mismatched control")
            proposals = actions(w, p, other)
            line = [page, cut, p, proposals]
            output.write(
                json.dumps(line, ensure_ascii=False, separators=(",", ":")) + "\n"
            )
            if i % 25000 == 24999:
                print(i + 1, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    write(Writer(), parser.parse_args().split)
