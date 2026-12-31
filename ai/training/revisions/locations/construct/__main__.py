"""Try an earlier paragraph and a visible passage of unknown completeness."""

from __future__ import annotations

import argparse
import json
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import tokenize
from ai.training.revisions.locations.construct import confirm, prepare, write
from ai.training.revisions.locations.construct.text import origins
from ai.training.revisions.locations.construct.text import write as interval_writer

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.revisions.locations.construct.paths import Text


def explain(earlier: str, visible: str) -> Iterator[str]:
    """Run the same numeric operations and reveal the original spellings at the end."""
    ids: dict[str, int] = {}
    x = prepare.local(ids, tuple(tokenize(earlier).split()))
    y = prepare.local(ids, tuple(tokenize(visible).split()))
    labels = ("", *ids)

    def words(positions: Text) -> str:
        return " ".join(labels[i] for i in positions) or "(empty)"

    data = write.predict(x, y)
    options = data.choices()
    intervals = interval_writer.actions(data, origins.analyze(x, y, data), len(y))
    checked = confirm.read(json.dumps(confirm.compact(x, y, data)))
    yield f"Earlier        {words(x)}"
    yield f"Visible        {words(y)}"
    yield f"Matched        {data.length} of {len(y)} visible tokens"
    yield "Possible numbers of inserted words"
    yield "  Transfer every interval    " + ", ".join(map(str, data.required))
    yield "  Allow omissions            " + ", ".join(map(str, data.optional))
    yield "Complete proposals"
    methods = (
        ("First greatest path", options["primary"]),
        ("Agree at each gap", options["all_agree"]),
        ("Agree on interval text", intervals["text"]),
        ("Local counts", options["local"]),
        ("Check returns", checked["stable"]),
    )
    for name, action in methods:
        yield f"  {name:<23} {words(write.construct(y, action))}"
    alternatives = dict(data.ambiguous)
    first = dict(options["primary"])
    if first or alternatives:
        yield "Earlier intervals between visible words"
    for gap in sorted(first.keys() | alternatives.keys()):
        left = labels[y[gap - 1]] if gap else "Start"
        right = labels[y[gap]] if gap < len(y) else "End"
        values = alternatives.get(gap, (first.get(gap, ()),))
        choices = " | ".join(words(body) for body in values)
        yield f"  Gap {gap}   {left}   [ {choices} ]   {right}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("earlier")
    parser.add_argument("visible")
    args = parser.parse_args()
    for line in explain(args.earlier, args.visible):
        print(line)
