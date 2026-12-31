"""Independently audit the blind reading. Print counts only after verification."""

from __future__ import annotations

from argparse import ArgumentParser
from pathlib import Path

from ai.training.descriptions.checks.reading.replay.ballots import verify_votes
from ai.training.descriptions.checks.reading.replay.contrast import contrasts
from ai.training.descriptions.checks.reading.replay.delivery import verify_delivery
from ai.training.descriptions.checks.reading.replay.paired_delivery import paired_cards
from ai.training.descriptions.checks.reading.replay.paired_results import verify_paired
from ai.training.descriptions.checks.reading.replay.records import Folders
from ai.training.descriptions.checks.reading.replay.results import (
    clear_prompts,
    verify_results,
)
from ai.training.descriptions.checks.reading.replay.sample import (
    load,
    select,
    selected_novel,
)


def audit(split: str, stage: str, *, identity: bool) -> None:
    """Check packet delivery first. Access judgments only in an explicit scoring stage."""
    base = Path("tmp/symbols/descriptions")
    suffix = "identity" if identity else ""
    work = base / "checks" / "reading" / suffix / split
    archive = (
        work if split == "dev" else Path(__file__).parents[1] / suffix
    ) / "results"
    folders = Folders(work, archive)
    rows = load(base, split)
    sample, pools = select(rows, split)
    if identity:
        cases = contrasts(work / "pairs.tsv", split, rows, sample)
        cards = paired_cards(work, split, cases)
        coverage = f"{len(cases)} article pairs"
        if stage != "packets":
            verify_paired(folders, cases, cards, raw=stage == "originals")
    else:
        tags = verify_votes(base, split, sample)
        cards = verify_delivery(work, split, sample, tags, pools)
        coverage = f"{len(sample)} articles"
        if stage != "packets":
            verify_results(
                folders,
                sample,
                tags,
                cards,
                raw=stage == "originals",
                clear=clear_prompts(base, split, rows),
                selected_novel=selected_novel(base, split, sample),
            )
    print(
        f"Verified {split} {stage} across {coverage}, "
        f"{len(cards) // 2} distinct displayed answers, {len(cards)} tickets, "
        f"{len({c.reader for c in cards})} readers"
    )


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("stage", choices=("packets", "archive", "originals"))
    parser.add_argument(
        "--identity",
        action="store_true",
        help="Check the two-paragraph identity readings",
    )
    args = parser.parse_args()
    audit(args.split, args.stage, identity=args.identity)
