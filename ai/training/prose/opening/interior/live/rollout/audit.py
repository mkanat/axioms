"""Compare the exact-run shortcut with complete live drafts, including mistakes."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.prose.opening.interior.live.check import Audit
from ai.training.prose.opening.interior.live.reader import Interior
from ai.training.prose.opening.interior.live.rollout.batch import RECORD, WORK, Writer
from ai.training.prose.opening.interior.live.rollout.follow import (
    LIMIT,
    POLICIES,
    Route,
)
from ai.training.prose.opening.interior.live.rollout.step import generate, take
from ai.training.prose.opening.interior.live.view import trained
from ai.training.prose.opening.interior.resolve.run import DEST, starts
from ai.training.prose.opening.ledger import mapped

if TYPE_CHECKING:
    from ai.training.prose.live.write import Draft
    from ai.training.prose.opening.interior.resolve.run import Entry


def sample(split: str) -> set[int]:
    """Take the first two of each support length and sixteen evenly spaced cuts."""
    data = mapped(WORK / f"{split}.table")
    n = len(data) // RECORD.size
    spread = {j * n // 16 for j in range(16)}
    totals: Counter[tuple[str, int]] = Counter()
    jobs: set[int] = set()
    for j, row in enumerate(RECORD.iter_unpack(data)):
        for label, k in (("pair", row[1]), ("prefix", row[2])):
            if totals[(label, k)] < 2 or j in spread:
                jobs.add(row[0])
            totals[(label, k)] += 1
    return jobs


def compare(reader: Audit, route: Route, name: str, draft: Draft) -> Counter[str]:
    """Check every offered reply up to and including the first wrong step."""
    rule, mode = POLICIES[name]
    expected = reader.remap(route.expected)
    words = draft.words + ((0,) if draft.stop == "End" else ())
    n = 0
    for a, b in zip(expected, words, strict=False):
        if a != b:
            break
        n += 1
    result = route.follow(rule, mode)
    if result.hits != n:
        raise ValueError((route.i, name, "Incorrect exact run", n, result))
    written = 0
    for step in draft.steps[: result.calls]:
        x = route.at(written).options[rule]
        want = reader.remap(x.words)
        if (
            step.decision.reply != want
            or step.taken != want[: min(take(mode, x.k), LIMIT - written)]
        ):
            raise ValueError((route.i, name, "Different live decision"))
        written += len(step.taken)
    if result.calls > len(draft.steps):
        raise ValueError("Live writer stopped early")
    return Counter(
        {
            "drafts": 1,
            "calls": result.calls,
            "post_error": len(draft.steps) - result.calls,
            "with_extra": int(len(draft.steps) > result.calls),
            "matched_positions": n,
        }
    )


def draft_all(reader: Audit, writer: Writer, q: Entry) -> Counter[str]:
    """Generate on the visible text before obtaining the longer reference."""
    visible = reader.remap(tuple(reader.data.row(q.row, q.cut)))
    drafts = {
        k: generate(reader.reader, visible, rule, mode, LIMIT)
        for k, (rule, mode) in POLICIES.items()
    }
    pos = reader.data.starts[q.row] + q.cut
    end = min(pos + LIMIT, reader.data.starts[q.row + 1])
    reference = tuple(reader.data.text[pos:end])
    route = Route(writer.read, q.number, reference)
    counts: Counter[str] = Counter()
    for name, draft in drafts.items():
        counts.update(compare(reader, route, name, draft))
    return counts


def run(split: str) -> None:
    """Reproduce every commitment policy and its first missed position."""
    jobs = sample(split)
    writer = Writer(split)
    counts: Counter[str] = Counter()
    with Interior(trained()) as reader:
        audit = Audit(reader, split)
        for s in starts(DEST / f"{split}.table"):
            if s.entry.number in jobs:
                counts.update(draft_all(audit, writer, s.entry))
                counts["openings"] += 1
                jobs.remove(s.entry.number)
    if jobs:
        raise ValueError("Missing opening")
    print(split, len(POLICIES), "policies")
    for name in (
        "openings",
        "drafts",
        "calls",
        "matched_positions",
        "with_extra",
        "post_error",
    ):
        print(name, counts[name])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
