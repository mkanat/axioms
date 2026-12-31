"""Try observed boundary changes on one complete statement or a pair of statements."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import tokenize
from ai.training.simple.shapes.ballot import Bank
from ai.training.simple.shapes.compose import chain
from ai.training.simple.shapes.observe import load
from ai.training.simple.shapes.rows import bodies, opening
from ai.training.simple.shapes.write import direct, nominate

if TYPE_CHECKING:
    from ai.training.simple.shapes.compose import Chain
    from ai.training.simple.shapes.rows import Words


EXAMPLE = "Lorin Vexley (born 14 May 1982) is a writer who wrote three books."
LABELS = {
    "repeat": "Repeat at the new opening",
    "relocate": "Move the inner Collection",
    "transfer": "Repeat after changing the origin",
    "early": "Repeat first, then move",
    "late": "Move first, then repeat",
}


def show(label: str, text: Words, end: str) -> None:
    """Show every normalized token, including the implied final mark."""
    print(f"\n{label}")
    print(*text, end)


def original(text: Words, *, split: bool) -> None:
    """Give a literal proposal and the opportunities actually observed around it."""
    data = load()
    first = Bank(direct(data, split=split), data.end, split=split)
    evidence = first.compare(text)
    for method in ("joint", "across"):
        m = nominate(evidence, text, method)
        if m is None:
            continue
        show(f"Local exchange ({method})", m.apply(text), data.end)
        a, b = text[m.first : m.stop], m.insert
        print(" ", *(a or ("∅",)), "→", *(b or ("∅",)))
        vote = evidence.votes.get(m)
        if vote:
            print(
                f"  {len(vote.before)} pages match at least one earlier position, "
                f"{len(vote.after)} a later one, {len(vote.both)} both."
            )


def explain(c: Chain, text: Words, *, split: bool) -> None:
    """Show which applications are reversible without telling the inverse the order."""
    answers = c.split(text) if split else c.join(text)
    if split:
        anchor = c.echo.global_rule.anchor
        i = anchor.locate(text)
        if i is not None:
            print(
                f"\nPossible next opening by repeating {text[i]!r}, "
                f"found at {anchor.delta:+} from {anchor.mass!r}."
            )
    for role, label in LABELS.items():
        output = answers[role]
        if output is None:
            continue
        show(label if split else "Inverse of " + label.lower(), output, c.end)
        if output.count(c.end) == 2:
            if c.blind(output) == {text}:
                print(
                    "  Both possible orders were checked. Only the input was recovered."
                )
            else:
                print("  The inverse did not recover the input uniquely.")


def demo(sentence: str) -> None:
    """Determine the role of the supplied text by the learned boundary mark."""
    material = chain()
    mark = material.end
    tokens = tuple(tokenize(sentence).casefold().split())
    if not tokens or tokens[-1] != mark:
        raise ValueError("Include a terminal boundary mark.")
    units = bodies(tokens, mark)
    print("Experimental proposals can alter facts. Review each before use.")
    if len(units) == 3 and all(units):
        show("Supplied", tokens[:-1], mark)
        recovered = material.blind(tokens[:-1])
        if len(recovered) == 1:
            show("Unique recovery", next(iter(recovered)), mark)
        else:
            print("No unique recovery from either order.")
        return
    split = len(units) == 1
    text = opening(units, mark, split=split)
    if len(units) > 2 or not text:
        raise ValueError(
            "Supply one to three complete units within the protocol's length bounds."
        )
    show("Supplied", text, mark)
    original(text, split=split)
    explain(material, text, split=split)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "text", nargs="?", default=EXAMPLE, help="one, two or three complete statements"
    )
    try:
        demo(parser.parse_args().text)
    except ValueError as error:
        parser.error(str(error))
