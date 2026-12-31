"""Score both members of each independently written contrast together."""

from __future__ import annotations

from collections import Counter
from itertools import batched
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.discover_movements.concordance import Pairs, distant
from ai.training.discover_movements.discovery import observe
from ai.training.discover_movements.mine import DATA
from ai.training.discover_movements.prefix import Prefix
from ai.training.discover_movements.requests import responses, tasks
from ai.training.discover_movements.write import Writer, edges

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.discover_movements.mine import Words
    from ai.training.discover_movements.requests import Task
    from ai.training.discover_movements.write import Parts, Result

type Flags = dict[str, bool]


def attempt(t: Task, choices: list[Result], pairs: Pairs) -> Flags:
    """Use the observed movement to supply one full row without any new opening."""
    if not choices:
        return {}
    best = max(choices, key=lambda r: r.aligned)
    width = max(choices, key=lambda r: r.widths)
    direct = max(choices, key=lambda r: (pairs.score(r.text()), r.widths))
    joint = max(
        choices, key=lambda r: (r.aligned[0], pairs.score(r.text()), r.aligned[1:])
    )
    return {
        "pieces": best.choice.pieces == t.pieces,
        "best": best.text() == t.full,
        "width": width.text() == t.full,
        "direct": direct.text() == t.full,
        "joint": joint.text() == t.full,
        "possible": any(r.text() == t.full for r in choices),
    }


def complete(t: Task, writer: Writer) -> Flags:
    """Give the visible opening, keeping the actual cuts and word concealed."""
    changed = writer.write(t.source, t.prefix)
    if not changed:
        return {}
    text = changed.rows()[1]
    return {
        "complete": text == t.full,
        "next": text[len(t.prefix)] == t.answer,
        "cuts": changed.pieces == t.pieces,
    }


def marked(t: Task, writer: Prefix, parts: Parts, idx: Index) -> Flags:
    """Read the prefix alone, then test the separate condition with given cuts."""
    answer = t.answer
    guesses = writer.predictions(t.prefix, parts, idx)
    flags = {k: v == answer for k, v in guesses.items()}
    true = tuple(t.pieces[j - 1] for j in writer.parts)
    origin = writer.order[0]
    token = origin, edges(true)[origin]
    known = writer.table.get(token, Counter())
    flags.update(
        {
            "visible_division": parts == true,
            "known": bool(known),
            "unseen": not known,
            "witness": known[answer] > 0,
            "given": writer.next(true) == answer,
            "without": writer.next(true, writer.order[1:]) == answer,
        }
    )
    return flags


def novelty(t: Task, idx: Index, far: set[Words]) -> Flags:
    """Check source reuse and the two joins around the inserted word."""
    n = len(t.prefix)
    local = idx.encode(t.full[n - 1 : n + 2])
    return {
        "far": t.source in far and t.full in far,
        "new_source": not idx.contains(idx.encode(t.source)),
        "new_full": not idx.contains(idx.encode(t.full)),
        "new_left": not idx.contains(local[:2]),
        "new_right": not idx.contains(local[1:]),
        "new_triple": not idx.contains(local),
        "new_opening": not idx.contains(idx.encode(t.prefix)),
    }


def tally(results: Sequence[Flags], name: str) -> None:
    """Use each paired request once, retaining failures on either side."""
    counts = Counter()
    both = Counter()
    for x, y in batched(results, 2):
        for k in sorted(x.keys() | y.keys()):
            counts[k] += int(x.get(k, False)) + int(y.get(k, False))
            both[k] += int(x.get(k, False) and y.get(k, False))
    print(name, len(results), dict(counts))
    print(name, len(results) // 2, "pairs", dict(both))


def study(items: list[Task], writer: Writer, prefix: Prefix) -> list[Flags]:
    """Test the chosen family with neither goal word nor placement supplied."""
    idx = Index(DATA / "index")
    options = [list(writer.choices(t.source)) for t in items]
    pairs = Pairs(x.text() for group in options for x in group)
    pairs.read()
    far = distant(row for t in items for row in (t.source, t.full))
    parts = [prefix.divide(t.prefix) for t in items]
    prefix.observe_raw(parts)
    votes = responses(items)
    print("different intervening words", len({t.pieces[0][-1] for t in items}))
    print("review agreement", sum(a == b for a, b in votes.values()))
    results = []
    for t, p, o in zip(items, parts, options, strict=True):
        ok = votes[t.label()] == (t.answer, t.answer)
        result = (
            {"ok": ok}
            | attempt(t, o, pairs)
            | complete(t, writer)
            | marked(t, prefix, p, idx)
            | novelty(t, idx, far)
        )
        results.append(result)
        print(t.label(), " ".join(k for k, v in result.items() if v))
    return results


if __name__ == "__main__":
    rules, examples = observe()
    data = list(tasks())
    training = examples["insert"]
    scores = study(data, Writer(rules["insert"].rule, training), Prefix(training))
    tally(scores, "all")
    for flag in ("ok", "known", "witness", "far", "new_triple"):
        tally(
            [
                e
                for group in batched(scores, 2)
                if all(r[flag] for r in group)
                for e in group
            ],
            flag,
        )
    for i in range(4):
        tally(scores[i * 32 : i * 32 + 32], f"levels_{i}")
