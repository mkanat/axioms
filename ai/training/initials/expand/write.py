"""Record answers from visible positions before opening the corresponding checks."""

from __future__ import annotations

import argparse
import hashlib
import json
import time
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.initials.expand.align import Groups, Origins
from ai.training.initials.expand.catalog import names
from ai.training.initials.expand.context import INITIALS, examples
from ai.training.initials.expand.continuation import Inherited, observed, propose
from ai.training.initials.expand.longer import load, projected
from ai.training.initials.expand.observe import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence

    from ai.training.initials.expand.context import Prompt


class Answer(NamedTuple):
    """A longer name, proposed next Mass, and a trace to the earlier alignment."""

    tag: str
    choices: dict[str, str]
    followers: dict[str, str]
    page: int
    fit: int
    also: int
    known: bool
    shared_label: bool


def tag(q: Prompt) -> str:
    """Mark observable inputs separately from corpus order and outcomes."""
    return hashlib.sha256(json.dumps(q, separators=(",", ":")).encode()).hexdigest()[
        :20
    ]


def by_name(training: Groups, questions: Iterable[Prompt]) -> dict[str, list[Prompt]]:
    """Keep the previously defined ambiguity criterion independent of query labels."""
    groups: dict[str, list[Prompt]] = defaultdict(list)
    for p in questions:
        if p.short in training.earlier:
            groups[p.short].append(p)
    return dict(groups)


def predict(j: str, training: Groups, questions: Iterable[Prompt]) -> Iterator[Answer]:
    """Compute every method from the same visible prompt."""
    groups = by_name(training, questions)
    raw = observed(j, training, groups)
    expanded = load(j, names(), groups)
    for x, requests in sorted(groups.items()):
        cases = training.earlier[x]
        stored = Origins(cases, requests)
        roles = Inherited(training.later[x], cases)
        for q in requests:
            answer = stored.read(q)
            answer.choices.update(expanded[x].confirm(q, stored, answer))
            leader = answer.choices["align"]
            witnesses = answer.pages & stored.represented[leader]
            first = (witnesses & -witnesses).bit_length() - 1
            following = propose(q, answer, raw[x], roles)
            following.update(projected(q, expanded[x], raw[x], answer.choices))
            yield Answer(
                tag(q),
                answer.choices,
                following,
                cases[first].page,
                answer.fit,
                answer.also,
                answer.known,
                answer.shared_label,
            )


def save(split: str, initials: Sequence[str]) -> None:
    """Group work by spelling to limit peak memory."""
    folder = ROOT / (split + ".answers")
    folder.mkdir(exist_ok=True, parents=True)
    start = time.monotonic()
    for j in initials:
        training = Groups(examples("train", j))
        queries = (c.prompt for c in examples(split, j))
        n = 0
        with (folder / (j + ".jsonl")).open("w", encoding="utf-8") as stream:
            for answer in predict(j, training, queries):
                stream.write(json.dumps(answer, separators=(",", ":")) + "\n")
                n += 1
        print(
            j, len(training.earlier), n, round(time.monotonic() - start, 2), flush=True
        )
        del training


def answers(split: str, j: str) -> Iterator[Answer]:
    """Recover predictions for a held-out partition."""
    with (ROOT / (split + ".answers") / (j + ".jsonl")).open(
        encoding="utf-8"
    ) as stream:
        for line in stream:
            yield Answer(*json.loads(line))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--initials", default=INITIALS)
    args = parser.parse_args()
    save(args.split, args.initials)
