"""Score the same prompts while holding every supporting exchange count fixed."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.revisions.meaning.size.reveal import ALL, NONE
from ai.training.revisions.meaning.size.run import (
    DIR,
    GROUPS,
    SIZES_DRAW,
    Sample,
    key,
)
from ai.training.revisions.meaning.size.score import (
    FIELDS,
    Counts,
    conditions,
    inventory,
    output,
    targets,
)

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.revisions.meaning.size.score import Output, Target


def check(
    target: Target,
    previous: Output,
    now: Output,
    full: Output,
    *,
    hidden: bool,
) -> None:
    """Test invariants for fixed alternatives, fixed ties and growing visible evidence."""
    for row in (previous, now):
        if (
            row.x != target.x
            or row.x != full.x
            or row.offered != full.offered
            or row.answers[0] != full.answers[0]
        ):
            raise ValueError("Page-only choice or offering changed")
    if not (
        previous.adjacent <= now.adjacent <= full.adjacent
        and previous.same <= now.same <= full.same
    ):
        raise ValueError("Revealing more lost existing evidence")
    if hidden and (now.same or now.adjacent or len(set(now.answers)) != 1):
        raise ValueError("Hidden positions still influenced the choice")


def summarize(
    draw: Sample,
    requests: Iterable[tuple[Target, Output, Output, Output]],
    pairs: set[int],
) -> Iterator[str]:
    """Report nested changes separately for each disjoint block."""
    rows: dict[str, Counts] = defaultdict(Counts)
    for t, old, new, observed in requests:
        check(t, old, new, observed, hidden=draw.width == 0)
        available = key(t.x, t.y) in pairs
        for g in conditions(t, observed, observed, known=available):
            if g != "constant_pool":
                rows[g].add(t, new, old, available=available)
    for group, count in rows.items():
        yield f"{draw.group} {draw.width} {group} {count.row()}"


def report() -> str:
    """Keep the zero and full visibility endpoints for each step comparison."""
    held = targets()
    pairs = inventory(DIR / "full.pairs")
    hidden = output(DIR / (NONE.name + ".visible"), pairs)
    full = output(DIR / (ALL.name + ".visible"), pairs)
    rows = ["block buckets group " + FIELDS]
    for group in GROUPS:
        prior = hidden
        for width in (0, *SIZES_DRAW, 300):
            draw = Sample(group, width)
            if width in {0, 300}:
                current = hidden if width == 0 else full
            else:
                current = output(DIR / (draw.name + ".visible"), pairs)
            requests = zip(held, prior, current, full, strict=True)
            rows.extend(summarize(draw, requests, pairs))
            prior = current
    return "\n".join(rows) + "\n"


if __name__ == "__main__":
    (DIR / "exposure").write_text(report(), encoding="ascii")
