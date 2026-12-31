"""Feed the entire prompt as unmarked prose, with no supplied transfer depth."""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import cycle
from typing import TYPE_CHECKING, Literal

from ai.training.parallel.align import winners
from ai.training.parallel.compose import extend
from ai.training.parallel.revision.blocks import examples, project, rank, split
from ai.training.parallel.revision.choose import events
from ai.training.parallel.revision.later.run import scenarios
from ai.training.parallel.revision.later.transcript import aligned, make
from ai.training.parallel.revision.panel import Trial
from ai.training.parallel.revision.regroup import report
from ai.training.parallel.revision.signals import locate

if TYPE_CHECKING:
    from ai.training.parallel.align import Row
    from ai.training.parallel.revision.blocks import Example
    from ai.training.parallel.revision.later.transcript import Labels, Register
    from ai.training.parallel.revision.panel import Case
    from ai.training.parallel.revision.signals import Signal

type Measure = Literal["signed", "side", "absolute"]
type Layout = Literal["front", "late", "mixed"]
MEASURES: tuple[Measure, ...] = ("signed", "side", "absolute")


def coord(d: int, method: Measure) -> int:
    """Remove distance or sign only where the carried offset is checked."""
    if method == "absolute":
        return abs(d)
    if method == "side":
        return 1 if d > 0 else -1
    return d


def carry(rows: Register, s: Signal, method: Measure) -> tuple[int, int]:
    """Find the first unbalanced vote at any depth, or stop at exhaustion."""
    records = [row for row in rows if not any(w in row for w in s)]
    later = {(coord(j, method), w) for j, w in events(rows, (s.new,))}
    current = aligned(rows, s)
    used = {d: set(pairs) for d, pairs in current.items()}
    depth = 0
    while any(current.values()):
        vote = 0
        for d, pairs in current.items():
            for x, y in pairs:
                if len(x) == len(y) == 1:
                    vote += int((coord(d, method), x[0]) in later)
                    vote -= int((coord(d, method), y[0]) in later)
        if vote:
            return vote, depth
        for d, pairs in current.items():
            current[d] = extend(records, used[d], pairs)
            used[d].update(current[d])
        depth += 1
    return 0, -1


def reconsider(
    rows: list[Row], x: Example, y: Example, method: Measure
) -> list[tuple[int, int]]:
    """Require other observations of all three Masses, starting nearest the request."""
    for a, b, c in zip(x.past[::-1], y.past[::-1], x.current[::-1], strict=False):
        u = x._replace(past=(a,), current=(c,))
        v = y._replace(past=(b,), current=(c,))
        other = rows.copy()
        for record in (a, b, c):
            other.remove(tuple(w.casefold() for w in record))
        candidates = [
            s for s in locate(u, v) if all(any(w in r for r in other) for w in s)
        ]
        if candidates:
            return [carry(tuple(other), s, method) for s in candidates]
    return []


def complete(
    text: str, method: Measure = "signed", *, trim: bool = False, again: bool = False
) -> tuple[list[Row], list[int]]:
    """Use a single prefix, with no answer, scenario vocabulary or segmentation."""
    options = examples(text)
    scores = [rank(x)["whole"] for x in options]
    top = [r for r, n in zip(options, scores, strict=True) if n == max(scores)]
    if trim and top:
        width = min(min(len(x.past), len(x.current)) for x in top)
        if width:
            top = [
                x._replace(past=x.past[-width:], current=x.current[-width:])
                for x in top
            ]
    outputs = [project(r, separate=False) for r in top]
    if len(top) != 2:
        return winners(outputs), []
    rows, _ = split(text.casefold())
    traces = (
        reconsider(rows, top[0], top[1], method)
        if again
        else [carry(tuple(rows), s, method) for s in locate(*top)]
    )
    vote = sum(v for v, _ in traces)
    depths = [d for _, d in traces]
    if vote:
        return [outputs[0 if vote > 0 else 1]], depths
    return winners(outputs), depths


def stitch(
    text: str,
    extra: Register,
    *,
    layout: Layout = "front",
    shift: tuple[str, ...] = (),
) -> str:
    """Write cues into the prompt at selected positions, then erase all bars."""
    chunks = [x.strip() for x in text.split("|")]
    locations = (
        cycle(range(len(chunks)))
        if layout == "mixed"
        else cycle([0 if layout == "front" else len(chunks) - 1])
    )
    for i, row in zip(locations, extra, strict=False):
        words = " ".join(row).replace(" .", ".")
        if shift and row[2] in shift:
            words = words.replace(" wrote ", " wrote only ").replace(
                " to ", " back to "
            )
        chunks[i] = words + " " + chunks[i]
    return " ".join(chunks)


def run(q: Case, labels: Labels, *, show: bool) -> Trial:
    """Test placement, depth, offset, identity and contradictory observations."""
    results = {}
    original = make(labels, depth=1)
    texts = {
        "one": stitch(q.text, original),
        "two": stitch(q.text, make(labels, depth=2)),
        "flip": stitch(q.text, make(labels, depth=1, flip=True)),
        "reverse": stitch(q.text, make(labels, depth=1, reverse=True)),
        "none": stitch(q.text, make(labels, depth=1, remove=True)),
        "late": stitch(q.text, original, layout="late"),
        "mixed": stitch(q.text, original, layout="mixed"),
        "spaced": stitch(q.text, original, shift=labels[2:]),
    }
    possible = any(
        project(r, separate=False) == q.answer for r in examples(texts["one"])
    )
    for name, text in texts.items():
        for method in MEASURES:
            given, depths = complete(text, method)
            key = f"{name}_{method}"
            if show:
                print(q.name, key, depths, int(given == [q.answer]), given)
            results[key] = given
        for key, trim, again in (
            ("trim", True, False),
            ("again", False, True),
            ("both", True, True),
        ):
            given, depths = complete(text, trim=trim, again=again)
            if show:
                print(q.name, name + "_" + key, depths, int(given == [q.answer]), given)
            results[name + "_" + key] = given
    return Trial(results, q.answer, possible)


def main() -> None:
    """Report controls on all original scenarios with new cues."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", action="store_true")
    parser.add_argument("--prompt")
    args = parser.parse_args()
    if args.prompt:
        for rule in MEASURES:
            print(rule, complete(args.prompt, rule))
        print("both", complete(args.prompt, trim=True, again=True))
        return
    data = []
    for t in scenarios():
        a, b = t.pair(new=True)
        data.append(
            (run(a, t.labels, show=args.trace), run(b, t.labels, show=args.trace))
        )
    report("one", data)
    for rule in data[0][0].market:
        counts = Counter(
            "right"
            if x.market[rule] == [x.need]
            else "other"
            if x.market[rule] == [y.need]
            else "tie"
            if len(x.market[rule]) > 1
            else "miss"
            for a, b in data
            for x, y in ((a, b), (b, a))
        )
        print(rule, dict(counts))


if __name__ == "__main__":
    main()
