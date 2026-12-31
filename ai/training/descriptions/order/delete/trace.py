"""Replay a development success and failure using only the earlier teaching projection."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai.training.descriptions.order.delete.audit import Independent
from ai.training.descriptions.order.delete.prepare import DIRECTORY
from ai.training.descriptions.order.delete.score import cases
from ai.training.descriptions.order.delete.words import unknown
from ai.training.descriptions.order.prepare import WORK
from ai.training.descriptions.order.write import teaching

if TYPE_CHECKING:
    from ai.training.descriptions.order.delete.score import Case


def illustrates(item: Case, unseen: set[str]) -> bool:
    """Require a genuine choice among words in the paragraph at two or more origins."""
    tokens = item.prior.target
    return (
        len(tokens) == len(set(tokens))
        and all(t.isalpha() for t in tokens)
        and item.local
        and item.word in unseen
        and not item.given.observations
        and item.given.choices["generic"].evidence[0] >= 2
        and item.prior.winners["joint"][0] == item.prior.truth
    )


def show(item: Case, counts: Independent) -> None:
    """Check all decisions independently and report every term contributing to two words."""
    request = item.given
    counts.check(request)
    selected = request.choices["generic"]
    words = request.paragraph.split()
    print("Development ordinal", item.prior.ordinal)
    print("Supplied", *request.known)
    print("Recorded", *item.prior.target)
    print("Choice", selected.word, "missing", item.word)
    print("Earlier fillings for the supplied words", request.observations)
    for proposed in dict.fromkeys((selected.word, item.word)):
        print("Candidate", proposed, "at", words.index(proposed) + 1)
        supporting = total = 0
        for origin in sorted(set(request.known).intersection(words) - {proposed}):
            gap = words.index(proposed) - words.index(origin)
            evidence = counts.generic[(origin, gap)]
            votes = evidence.transfer()
            supporting += bool(votes)
            total += votes
            print(
                origin,
                words.index(origin) + 1,
                f"{gap:+d}",
                votes,
                *sorted(evidence.types),
                sep="\t",
            )
        print("Origins", supporting, "observations", total)
        if proposed == selected.word and selected.evidence != (supporting, total, 0, 0):
            raise ValueError("Different support for the recorded choice")


def main() -> None:
    """Keep the first hit and first miss among qualifying development comparisons."""
    source = teaching("dev", WORK)
    novel = unknown(DIRECTORY / "dev.gold", source)
    found: dict[bool, Case] = {}
    for item in cases("dev", DIRECTORY, WORK):
        if illustrates(item, novel):
            found.setdefault(item.success("generic"), item)
            if len(found) == 2:
                break
    if len(found) != 2:
        raise ValueError("Expected both a hit and a miss")
    counts = Independent(x.given for x in found.values())
    counts.scan(source)
    for answer in (True, False):
        show(found[answer], counts)


if __name__ == "__main__":
    main()
