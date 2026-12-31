"""Make paired comparisons against the strongest matched unaltered description."""

from __future__ import annotations

import argparse
from collections import defaultdict
from contextlib import ExitStack
from typing import TYPE_CHECKING

from ai.training.descriptions.write.channel import Trial
from ai.training.descriptions.write.encode import root
from ai.training.descriptions.write.score import (
    Answer,
    Figures,
    articles,
    groups,
    trial,
    verify,
    write,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path
    from typing import TextIO

    from ai.training.descriptions.write.score import Panel


def admission(fields: list[int]) -> Iterator[str]:
    """Identify whether the supplied opening required a change of origin."""
    pages, _, _, _, exact, tail, _ = fields
    if exact:
        yield "whole_prefix"
    elif tail:
        yield "changed_origin"
    else:
        yield "literal_needed"
    if not pages:
        yield "no_source"


def tally(
    panel: Panel,
    labels: list[str],
    page: int,
    truth: Answer,
    values: dict[str, Answer],
) -> None:
    """Compare against the previous controls in the appropriate panels."""
    chosen = values.pop("selected")
    for name, prior in values.items():
        for group in labels:
            if group not in {"pairs", "before", "stop"} and name != "selected_raw":
                continue
            panel[(group, name)].add(page, truth, chosen, prior)


def evaluate(base: Path, current: Trial) -> Panel:
    """Measure the development selections separately on each source split."""
    split, mode = current
    blank = mode == "blank"
    folder = base / "breadth"
    for seal in (
        base / f"{split}.{mode}.sha256",
        folder / f"{split}.{mode}.sha256",
        base / f"{split}.selected.{mode}.sha256",
    ):
        verify(seal)
    baseline = dict.fromkeys(
        ("selected", "selected_raw", "literal", "shared", "repeated", "wider"), base
    )
    baseline.update(
        dict.fromkeys(
            ("broad", "positions", "linked", "linked_positions", "unaltered"), folder
        )
    )
    panel: Panel = defaultdict(Figures)
    with ExitStack() as stack:
        events = stack.enter_context(
            (folder / f"{split}.{mode}.events.tsv").open(encoding="utf-8")
        )
        rows: dict[str, TextIO] = {}
        for name, where in baseline.items():
            path = where / f"{split}.{name}.{mode}.tsv"
            rows[name] = stack.enter_context(path.open(encoding="utf-8"))
        for i, (paragraph, short) in enumerate(articles(split)):
            for k in range(1) if blank else range(1, len(short) + 1):
                page, cut, *fields = map(int, next(events).split())
                if (i, k) != (page, cut):
                    raise ValueError("Unexpected request order")
                values = trial(rows, i, k)
                if not short:
                    continue
                labels = list(groups(paragraph, short, k, blank=blank))
                if not blank and paragraph:
                    labels.extend(admission(fields))
                    if len(short) - k >= 2:
                        labels.append("several_left")
                tally(panel, labels, i, Answer("end", short[k:]), values)
        if events.readline() or any(f.readline() for f in rows.values()):
            raise ValueError("Unexpected extra replies")
    write(folder / f"{split}.{mode}.contrasts.tsv", panel)
    return panel


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("blank", "prefix"))
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    args = parser.parse_args()
    results = evaluate(root(pilot=False), Trial(args.split, args.mode))
    for (label, rule), v in sorted(results.items()):
        if label == "pairs" or rule == "selected_raw":
            print(label, rule, v.n, v.exact, v.changes, v.gains, v.losses)
