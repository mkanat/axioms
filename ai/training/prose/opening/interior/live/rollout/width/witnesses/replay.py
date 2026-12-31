"""Verify the fixed decision against continuations generated from raw prompts."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.prose.opening.interior.live.check import Audit
from ai.training.prose.opening.interior.live.reader import Interior
from ai.training.prose.opening.interior.live.rollout.batch import Writer
from ai.training.prose.opening.interior.live.rollout.exit.audit import agreement
from ai.training.prose.opening.interior.live.rollout.follow import LIMIT, Route
from ai.training.prose.opening.interior.live.rollout.step import COMPARE
from ai.training.prose.opening.interior.live.rollout.width.witnesses.live import (
    inspect,
    write,
)
from ai.training.prose.opening.interior.live.rollout.width.witnesses.report import (
    scores,
)
from ai.training.prose.opening.interior.live.rollout.width.witnesses.run import records
from ai.training.prose.opening.interior.live.view import trained

if TYPE_CHECKING:
    from ai.training.prose.opening.interior.live.rollout.width.run import TrialRow
    from ai.training.prose.opening.interior.live.rollout.width.witnesses.run import (
        Counts,
    )


def evaluate(
    check: Audit, rule: str, q: TrialRow, known: Counts, writer: Writer
) -> Counter[str]:
    """Submit the supplied prefix once, with and without each one-position change."""
    prompt = check.remap(tuple(check.data.row(q.row, q.cut)))
    reader = check.reader
    choice = inspect(reader, prompt, rule)
    actual = {
        method: write(reader, prompt, rule, choice, method)
        for method in ("outside", "opening_col", "stay")
    }
    pos = check.data.starts[q.row] + q.cut
    end = min(pos + LIMIT, check.data.starts[q.row + 1])
    route = Route(writer.read, q.number, tuple(check.data.text[pos:end]))
    if choice.counts != known or choice.k != route.at(0).options[rule].k:
        raise ValueError("Different support in live read")
    expected = scores(route, rule, known)
    reference = check.remap(route.expected)
    results: Counter[str] = Counter()
    for method, draft in actual.items():
        words = draft.words + ((0,) if draft.stop == "End" else ())
        n = agreement(words, reference)
        if n != expected[method]:
            raise ValueError((q.number, rule, method, "Different continuation"))
        results["drafts"] += 1
        results["length"] += len(words)
        results["matches"] += n
    results[rule] += 1
    results["outside"] += bool(known.different)
    return results


def run(split: str) -> None:
    """Take two at each consensus length and level of remaining support."""
    seen: Counter[tuple[str, int, str]] = Counter()
    counts: Counter[str] = Counter()
    with Interior(trained()) as reader:
        check = Audit(reader, split)
        writer = Writer(split)
        for q, pair, prefix in records(split):
            for rule, x, c in zip(
                COMPARE, (q.pair, q.prefix), (pair, prefix), strict=True
            ):
                if not c.n:
                    continue
                group = "outside" if c.different else "inside" if c.keep else "none"
                key = rule, x.k, group
                if seen[key] < 2:
                    counts.update(evaluate(check, rule, q, c, writer))
                seen[key] += 1
    print(split)
    for key in (*COMPARE, "outside", "drafts", "length", "matches"):
        print(key, counts[key])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
