"""Expose every new opening and supporting observation along a recursive decision path."""

from __future__ import annotations

import subprocess
from typing import TYPE_CHECKING

from ai.training.descriptions.expand import draft, ledger, run

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.descriptions.expand import cards, longer
    from ai.training.descriptions.expand.inputs import Ids


def compose(index: Path, folder: Path) -> Iterator[draft.Draft]:
    """Reopen the same request and train on none of the newly generated words."""
    path = folder / "drafts"
    subprocess.run(
        [run.build("generate", folder), index, folder / "input", path],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    return (record for record in draft.read(path) if record.name == "reciprocal_again")


def describe(
    trace: draft.Trace, d: Ids, words: list[str], source: longer.Rebuild
) -> str:
    """Show the exact Masses exchanged between the two matched descriptions."""
    if trace.donor == ledger.MISSING:
        return "no eligible source"
    how = (
        f"article {trace.donor} after {trace.cut}, "
        f"{trace.votes}/{trace.sites} votes, suffix {trace.suffix}"
    )
    if trace.mode and trace.inserted:
        start = source.s_starts[trace.donor] + trace.left
        old = source.short[start : start + trace.removed]
        new = d[trace.left : trace.left + trace.inserted]
        changed = " ".join(words[t] for t in old)
        filling = " ".join(words[t] for t in new)
        how += f", try {changed} → {filling}"
        if trace.position != ledger.MISSING:
            how += f" at +{trace.position + 1}"
        if trace.earlier:
            how += ", also in prefix"
    if trace.tied:
        how += ", tied"
    return how


def steps(
    record: draft.Draft,
    q: cards.Prompt,
    words: list[str],
    source: longer.Rebuild,
    limit: int,
) -> Iterator[str]:
    """Limit the printed sequence while distinguishing actual End from reaching the cap."""
    if (
        not record.reopen
        or record.number != q.number
        or limit % 6
        or not 0 < limit <= 36
    ):
        raise ValueError("Expected six-position decisions on the same request")
    yield "  reciprocal after reopening"
    for i, step in enumerate(record.steps[: limit // 6]):
        pos = 6 * i
        seq = [words[t] for t in record.words[pos : pos + 6]]
        if len(seq) < 6:
            seq.append(("[limit]", "[End]", "[pass]")[record.halt])
        elif pos + 6 == limit:
            seq.append("[limit]")
        info = describe(step, q.description, words, source)
        yield f"    +{pos + 1}  {' '.join(seq)}  [{info}]"
