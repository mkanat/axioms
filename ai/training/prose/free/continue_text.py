"""Follow each writer along its own path to End, abstention or the requested limit."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.combined.live import selected
from ai.training.prose.live.write import Draft, Step

if TYPE_CHECKING:
    from ai.training.prose.free.questions import Prompt
    from ai.training.prose.live.engine import Decision, Reader
    from ai.training.prose.live.names import Words


class Writer(NamedTuple):
    """A command-line rule with an explicit unit of commitment."""

    name: str
    rule: str
    stride: int
    omit_previous: bool = False


def writers(*, pilot: bool) -> list[Writer]:
    """Choose each comparison on its own question, then cross the units."""
    literal = {"next": "short_one_col", "six": "short_one"} if pilot else selected()
    return [
        Writer("literal1", literal["next"], 1),
        Writer("literal6", literal["six"], 6),
        Writer("history1", "history_col", 1),
        Writer("history6", "history", 6),
        Writer("combined1", "combined_col", 1),
        Writer("combined6", "combined", 6),
        Writer("whole1", "combined", 1),
        Writer("column6", "combined_col", 6),
        Writer("alone6", "combined", 6, omit_previous=True),
        Writer("one6", "one", 6),
        Writer("one1", "one_col", 1),
    ]


def advance(
    reader: Reader, question: Prompt, policies: list[Writer], limit: int = 36
) -> dict[str, Draft]:
    """Share repeated lookups when two of the writers have produced the same text.

    Reopen on the actual output. No writer gets the future length, the page
    number, another writer's ballot or an update to the supplied article.
    """
    if not question.prefix or limit < 1:
        raise ValueError("Use a nonempty opening and a positive limit")
    done: dict[str, Draft] = {}
    logs = {p.name: list[Step]() for p in policies}
    if len(logs) != len(policies):
        raise ValueError("Duplicate policy")
    queue: list[dict[Words, list[Writer]]] = [defaultdict(list) for _ in range(limit)]
    queue[0][()] = policies
    for offset, batch in enumerate(queue):
        for written, requests in batch.items():
            e = reader.inspect(question.prefix + written)
            choices: dict[tuple[str, bool], Decision] = {}
            for w in requests:
                key = w.rule, w.omit_previous
                if key not in choices:
                    older = () if w.omit_previous else question.earlier
                    choices[key] = reader.decide(e, w.rule, older)
                d = choices[key]
                use = d.reply[: min(w.stride, limit - offset)]
                logs[w.name].append(Step(e, d, use))
                if not use:
                    done[w.name] = Draft(written, "abstain", logs[w.name])
                elif use[-1] == 0:
                    done[w.name] = Draft(written + use[:-1], "End", logs[w.name])
                elif offset + len(use) == limit:
                    done[w.name] = Draft(written + use, "limit", logs[w.name])
                else:
                    queue[offset + len(use)][written + use].append(w)
        batch.clear()
    if done.keys() != logs.keys():
        raise ValueError("Unfinished writing")
    return done
