"""Read one local sealed opening and its answers with optional training attribution."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.prose.live.engine import Sources
from ai.training.prose.prompts.audit import bundle
from ai.training.prose.prompts.issue import STUDIES
from ai.training.prose.prompts.prepare import cases
from ai.training.prose.prompts.stream import TRACKS
from ai.training.prose.run import home

if TYPE_CHECKING:
    from ai.training.prose.prompts.audit import Bundle
    from ai.training.prose.prompts.prepare import TestCase
    from ai.training.prose.prompts.stream import Response


def render(r: Response) -> str:
    """Spell out the right edge so the reading horizon is explicit."""
    return " ".join((*r.words, f"[{r.stop}]"))


def display(
    run: Bundle, trial: TestCase, methods: list[str], sources: Sources | None
) -> None:
    """Print exact recorded words and the article sources where available."""
    item = trial.text
    print(trial.family, trial.tag)
    for earlier in item.earlier:
        print("Earlier", earlier, sep="\t")
    print("Current", item.prompt, sep="\t")
    if trial.options:
        print("Intended", " ".join(trial.goal()), sep="\t")
    if item.track not in {"labels", "roles"}:
        print("Author", render(trial.expected.first(TRACKS[item.track])), sep="\t")
    for q, a in run.rows():
        if q != item or (methods and a.method not in methods):
            continue
        print(a.method, render(a.response), sep="\t")
        if sources is not None:
            for step, (via, address) in enumerate(
                zip(a.via, a.address, strict=True), 1
            ):
                print(
                    step,
                    via,
                    sources.locate(address) if address else "no training address",
                    sep="\t",
                )


def main() -> None:
    """Use the named family in the original authored material."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("family")
    parser.add_argument("--track", choices=sorted(TRACKS), default="free")
    parser.add_argument("--tag", help="Variant ID. Omit to list when several exist.")
    parser.add_argument("--method", action="append", default=[])
    parser.add_argument("--sources", action="store_true")
    args = parser.parse_args()
    options = [
        q
        for q in cases()
        if q.text.track == args.track
        and q.family == args.family
        and (args.tag is None or args.tag == q.tag)
    ]
    if not options:
        parser.error("Unknown track, family or tag")
    if not set(args.method) <= set(STUDIES[args.track]):
        parser.error("Available methods include " + ", ".join(STUDIES[args.track]))
    if len(options) > 1:
        print("Available tags", *(q.tag for q in options), sep="\n")
        return
    display(
        bundle(),
        options[0],
        args.method,
        Sources(home(pilot=False)) if args.sources else None,
    )


if __name__ == "__main__":
    main()
