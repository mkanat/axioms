"""Print recurring-column witnesses and a constructed continuation after scoring."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.corpus.links.lookup import Paragraphs
from ai.training.prose.partners.agreement import enough, source
from ai.training.prose.partners.frames import frames
from ai.training.prose.partners.reader import Reader
from ai.training.prose.partners.records import panels, rules
from ai.training.prose.partners.rejoin import replies
from ai.training.prose.partners.trace import Trace

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.partners.records import Donor, Panel
    from ai.training.prose.partners.rejoin import Proposal


def evidence(train: Paragraphs, trace: Trace, p: Panel, donor: Donor) -> None:
    """Give one example of a two-sided match for this particular substitute."""
    side = 1 - donor.page % 2
    sites = [trace.checks.profiles.examples(w, side, {p.left}) for w in (p.x, donor.y)]
    a, b = (frames(list(rows.values())) for rows in sites)
    key = min(a.keys() & b.keys())
    print(f"shared positions -{key[0] + 1} +{key[2] + 1}")
    for name, group, sample in zip(("x", "y"), (a, b), sites, strict=True):
        trace.training(train, f"{name} example", list(sample)[min(group[key])])


def stages(train: Paragraphs, trace: Trace, p: Panel, bits: dict[str, int]) -> None:
    """Display counts at each stage with the first two distinct substitutions."""
    stage = source(p)
    proposal = p.choice(stage)
    fresh = not trace.checks.profiles.follows.has(p.x, proposal[0])
    print(f"Source {stage}, new pair {fresh}")
    for name in ("any", "pool", "across", "known"):
        w = p.votes[name]
        print(
            name,
            w.first_votes,
            "/",
            w.size,
            "forms",
            w.forms,
            "pages",
            w.pages,
            "eligible",
            enough(w),
        )
        if w.column:
            d = p.donors[w.column - 1]
            trace.training(train, name, d.position, p.width, 6)
    if stage == "one":
        return
    shown = set()
    for d, flags in zip(p.donors, p.members, strict=True):
        if flags & bits[stage] and d.words[0] == proposal[0] and d.y not in shown:
            trace.training(train, "contributor", d.position, p.width, 6)
            if stage == "across":
                evidence(train, trace, p, d)
            shown.add(d.y)
            if len(shown) == 2:
                return
    raise ValueError("Missing independent spellings")


def early(
    train: Paragraphs, trace: Trace, reader: Reader, p: Panel, proposed: Proposal
) -> None:
    """Locate the selected row supplying the last four positions of an early switch."""
    if not proposed.active:
        return
    lo, hi = reader.counts[p.x : p.x + 2]
    for pos in sorted(reader.positions[lo:hi]):
        tail = tuple(reader.text[pos + 1 : pos + 7])
        if 0 in tail:
            tail = tail[: tail.index(0)]
        tail += (0,) * (6 - len(tail))
        if tail[0] != proposed.words[0] and tail[1:] == proposed.words[1:]:
            trace.training(train, "early x", pos, 2, 6)
            return
    raise ValueError("Missing final observation")


def run(base: Path, split: str, wanted: set[int]) -> None:
    """Report the requested cuts with original source article and revision credits."""
    work = base / "prose" / "partners"
    trace = Trace(base, split, wanted)
    reader = Reader(base)
    bits = {name: 1 << i for i, name in enumerate(rules(work))}
    assembled = {
        cut: items["early"]
        for cut, arm, items in replies(work / f"{split}.rejoin")
        if arm == "across" and cut in wanted
    }
    print("Adapted from English Wikipedia contributors, CC BY-SA 4.0")
    print("https://creativecommons.org/licenses/by-sa/4.0/")
    with Paragraphs("train") as train, Paragraphs(split) as held:
        for p in panels(work, split):
            if p.number in wanted:
                trace.show(p, train, held)
                stages(train, trace, p, bits)
                if p.number in assembled:
                    early(train, trace, reader, p, assembled[p.number])
                wanted.remove(p.number)
                if not wanted:
                    return
    raise ValueError(f"Missing eligible cuts {sorted(wanted)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("cuts", nargs="+", type=int)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(ROOT / "prose" / "pilot" if args.pilot else ROOT, args.split, set(args.cuts))
