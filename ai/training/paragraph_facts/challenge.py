"""Check how changing the wording moves the query to one of two article positions."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from ai.training.paragraph_facts.learn import HERE
from ai.training.paragraph_facts.score import by_title, cases
from ai.training.paragraph_facts.write import Rules, unmatched

if TYPE_CHECKING:
    from ai.training.paragraph_facts.write import Link


def templates() -> list[tuple[str, str, str]]:
    """Read both sides of each comparison without access to the desired answers."""
    pairs = []
    for line in (HERE / "challenge.tsv").read_text(encoding="utf-8").splitlines():
        group, first, second = line.split("\t")
        if first.count("{name}") != 1 or second.count("{name}") != 1:
            raise ValueError("Expected two supplied names")
        if group == "order":
            terms = [
                Counter(unmatched("N", s.format(name="N"))) for s in (first, second)
            ]
            if terms[0] != terms[1]:
                raise ValueError("Different Masses")
        pairs.append((group, first, second))
    if Counter(t[0] for t in pairs) != {"ordinary": 4, "changed": 4, "order": 4}:
        raise ValueError("Changed pair list")
    return pairs


def evidence(role: Link | None) -> tuple[int, int, str, str, str, str, int, str]:
    """Keep all fields that affect the proposed joint continuation."""
    if not role:
        raise ValueError("Unanswered alternative")
    return (role.cue.width, role.cue.side, *role[1:])


def report() -> None:
    """Verify the same decision for every heading before reusing its saved offer."""
    rules = Rules(1)
    people = list(by_title(list(cases("title", 1))))
    print("pair group cue1 cue2 slot1 slot2 correct1 correct2 pairs")
    for i, (group, first, second) in enumerate(templates(), 1):
        used = set[tuple[str, str, int, int]]()
        earlier = later = both = 0
        for a, b, _, _ in people:
            name = a.request.title
            words = [unmatched(name, t.format(name=name)) for t in (first, second)]
            p, q = map(rules.link, words)
            if not p or not q:
                raise ValueError("Missing alternative")
            items = []
            for role in (p, q):
                item = (a, b)[role.cue.side]
                if evidence(item.answer.role) != evidence(role):
                    raise ValueError("Would need to generate a different offer")
                items.append(item.word("both"))
            used.add((p.cue.cue, q.cue.cue, p.cue.side, q.cue.side))
            earlier += items[0] == a.key.city[0]
            later += items[1] == b.key.city[1]
            both += tuple(items) == a.key.city
        if len(used) != 1:
            raise ValueError("Name affected projected role")
        print(i, group, *used.pop(), earlier, later, both)


if __name__ == "__main__":
    report()
