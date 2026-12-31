"""Keep the writer's chosen X and vary the restrictions on earlier articles."""

from __future__ import annotations

import argparse
from filecmp import cmp
from typing import TYPE_CHECKING

from ai.training.descriptions.meaning.discover import build, run
from ai.training.descriptions.meaning.write.effects import records
from ai.training.descriptions.meaning.write.input import output, source

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.descriptions.meaning.write.effects import Trace


def support(row: Trace, *, raw: bool) -> dict[str, bool]:
    """Ask whether the closest examples containing X also corroborate Y."""
    agrees = all(
        row["partner_" + key] == row["source_" + key] for key in ("agreement", "both")
    )
    votes = int(row["partner_raw_support" if raw else "partner_support"])
    majority = 2 * int(row["partner_closest"]) > int(row["source_closest"])
    return {
        "confirmed": agrees,
        "repeated": agrees and votes >= 2,
        "majority": agrees and majority,
    }


def conditional(folder: Path, *, raw: bool) -> None:
    """Retain a partner proposal when there is sufficient outside agreement."""
    suffix = "_raw.tsv" if raw else ".tsv"
    reports = {
        int(row["page"]): support(row, raw=raw)
        for row in records(folder / "groups.trace")
    }
    for method in ("confirmed", "repeated", "majority"):
        with (
            (folder / ("source" + suffix)).open(encoding="utf-8") as full,
            (folder / ("partner" + suffix)).open(encoding="utf-8") as linked,
            (folder / (method + suffix)).open("w", encoding="utf-8") as output_file,
        ):
            for use_x, use_y in zip(full, linked, strict=True):
                page = int(use_x.split("\t", 1)[0])
                output_file.write(
                    use_y if page in reports and reports[page][method] else use_x
                )


def compare(split: str, ratio: int, *, pilot: bool) -> None:
    """Verify that retaining Y exactly recovers the original whole replies."""
    if pilot and split != "dev":
        raise ValueError("Pilot only on dev")
    examples = output(pilot=pilot)
    questions = examples / (split + ".blank")
    where = questions / str(ratio)
    roles = where / "answers"
    out = where / "admit"
    run(
        build("write/admit"),
        source(pilot=pilot),
        examples,
        questions,
        roles / "main.trace",
        out,
        *(["pilot"] if pilot else []),
    )
    if not cmp(roles / "main.tsv", out / "partner.tsv", shallow=False):
        raise ValueError("Different replies with the partner restriction restored")
    conditional(out, raw=False)
    conditional(out, raw=True)


def main() -> None:
    """Use only already issued blank article responses for this check."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--ratio", type=int, required=True)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    compare(args.split, args.ratio, pilot=args.pilot)


if __name__ == "__main__":
    main()
