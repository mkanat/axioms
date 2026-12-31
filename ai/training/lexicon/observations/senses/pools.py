"""Keep the original candidate sets as anonymous lists of prefix query IDs."""

from __future__ import annotations

import json

from ai.training.lexicon.observations.senses.assign import selected
from ai.training.lexicon.observations.senses.propose import frames
from ai.training.lexicon.observations.senses.questions import ask, material, questions
from ai.training.lexicon.observations.senses.screen import WORK


def run() -> None:
    """Retain no answer, glossary, origin spelling or sense in the group file."""
    choices = frames()
    cases = material()
    index = questions()
    wanted: dict[int, list[list[int]]] = {}
    for _, x, pair in selected():
        if pair.arm != "continue":
            continue
        for i in (pair.first, pair.second):
            groups = [[x], *choices[x]]
            wanted[i] = [
                [index[ask(cases[i], y, prefix=True)] for y in sources]
                for sources in groups
            ]
    with (WORK / "groups.jsonl").open("w", encoding="utf-8") as f:
        for i, groups in sorted(wanted.items()):
            print(json.dumps([i, groups]), file=f)
    print(len(wanted), "prefixes")


if __name__ == "__main__":
    run()
