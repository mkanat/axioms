"""Locate agreement, recurrence and shared-page exposure among open nominations."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.alternates.common import DATA
from ai.training.alternates.discovery import Count
from ai.training.alternates.judge import doubles
from ai.training.alternates.nominate import forecasts
from ai.training.alternates.references import confirmed
from ai.training.alternates.shared import direct, pair
from ai.training.alternates.support import read as support
from ai.training.alternates.terms import registry

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.alternates.nominate import Winner
    from ai.training.alternates.references import Identity
    from ai.training.alternates.shared import Shared
    from ai.training.alternates.terms import Term


def groups(
    terms: tuple[int, int],
    matches: dict[int, Winner],
    shared: Shared,
    labels: dict[int, Identity],
    forms: list[Term],
) -> Iterator[str]:
    """Keep spellings, link roles and direct exposure separate."""
    x, y = terms
    yield "all"
    if y in matches and matches[y].partner == x:
        yield "mutual"
    if not shared.pages:
        yield "different_pages"
    if not shared.rows:
        yield "different_paragraphs"
    if not shared.lower and not shared.higher:
        yield "isolated"
    a, b = forms[x].text, forms[y].text
    yield "multi" if " " in a or " " in b else "single"
    if doubles(forms[x].letters).isdisjoint(doubles(forms[y].letters)):
        yield "no_letter_pairs"
    if set(forms[x].letters).isdisjoint(forms[y].letters):
        yield "no_letters"
    if x in labels and y in labels and labels[x].pages.isdisjoint(labels[y].pages):
        yield "independent"


def summarize(split: str) -> None:
    """Print the exact nomination-level data for reproducible example selection."""
    labels = confirmed(split)
    forms = registry()
    together = direct("open")
    strengths = support()
    choices: dict[tuple[int, str], dict[int, Winner]] = defaultdict(dict)
    tallies: dict[tuple[int, str, str], Count] = defaultdict(Count)
    for s in forecasts("near"):
        for method in ("aligned", "loose"):
            if s.choices[method].partner >= 0:
                choices[(s.level, method)][s.unit] = s.choices[method]
    with (DATA / f"{split}.verified").open("w", encoding="utf-8") as f:
        for (level, method), matches in sorted(choices.items()):
            for x, m in matches.items():
                y = m.partner
                joint = together[pair(x, y)]
                if method == "aligned":
                    group = strengths[pair(x, y)].group(m.score)
                    tallies[(level, method, group)].observe(labels, x, m)
                for group in groups((x, y), matches, joint, labels, forms):
                    tallies[(level, method, group)].observe(labels, x, m)
                if x in labels and y in labels and labels[x].separate(labels[y]):
                    a, b = labels[x], labels[y]
                    print(
                        level,
                        method,
                        m.score,
                        x,
                        y,
                        a.target,
                        b.target,
                        len(a.pages),
                        len(b.pages),
                        joint.pages,
                        joint.rows,
                        forms[x].text,
                        forms[y].text,
                        sep="\t",
                        file=f,
                    )
    print(
        "level method group ties issued verified same targets verified2 same2 targets2"
    )
    for key, tally in sorted(tallies.items()):
        print(*key, *tally.report())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    summarize(parser.parse_args().split)
