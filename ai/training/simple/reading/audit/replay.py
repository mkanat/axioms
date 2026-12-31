"""Reconstruct anonymous reading packets and check the independent response files."""

from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.simple.reading.audit.assignments import (
    allocate,
    assignment,
    coverage,
    inspect,
    requests,
    responses,
)
from ai.training.simple.reading.audit.inputs import DATA, completions, draw, openings
from ai.training.simple.reading.audit.numbers import numbers
from ai.training.simple.reading.audit.selection import relations, writing

if TYPE_CHECKING:
    from ai.training.simple.reading.audit.inputs import Panels

ROOT = DATA / "reading"
PUBLIC = Path(__file__).resolve().parents[1] / "ratings"
DEVELOPMENT = ("dev", "calibrate")


def panels(part: str, *, pilot: bool = False) -> Panels:
    """Derive supplementary panels from primary sample sizes, independently."""
    previous = panels("test") if part == "reserve" else {}
    pages = openings(part)
    print(
        part,
        "paired rows",
        len(pages),
        "clean",
        sum(row.clean for row in pages.values()),
    )
    views: Panels = {}
    if not previous or len(previous["visible"]) < 48:
        views.update(relations(part, pages))
    counts = Counter(i.group for i in previous.get("flow", []))
    if min(counts["different_8"], counts["different_0"]) < 16:
        path = DATA / "write" / ("pilot" if pilot else "") / f"{part}.free.tsv"
        for name, trials in writing(pages, completions(path, part, pages)).items():
            views[name] = [
                q for q in trials if not previous or q.group.startswith("different_")
            ]
    repeat = bool(previous) and len(previous["number"]) < 32
    sets = numbers(pages, disjoint=repeat)
    if not previous or repeat:
        views["number"] = sets["number"]
    if part != "test":
        views["balanced"] = sets["balanced"]
    return views


def replay(
    part: str,
    *,
    pilot: bool = False,
    check_ratings: bool = False,
    original: bool = False,
) -> None:
    """Write a private assignment index without recording any of the article text."""
    views = panels(part, pilot=pilot)
    base = ROOT / ("provisional" if pilot else "") / part
    if part not in DEVELOPMENT and set(views) != {
        path.parent.name for path in base.glob("*/packets.sha256")
    }:
        raise ValueError("Unexpected or missing panel")
    tickets: set[str] = set()
    tasks: set[bytes] = set()
    audit = ["view\tpacket\tticket\tarticle\tmethods\ttext_sha256\n"]
    for view, items in views.items():
        packets = allocate(view, items)
        coverage(items, packets)
        expected = inspect(view, packets, base / view)
        digest_key = assignment(base / view, packets)
        if part not in DEVELOPMENT:
            folder = PUBLIC / part / view
            if (folder / "packets.sha256").read_bytes() != expected:
                raise ValueError("Public packet manifest differs")
            if (folder / "assignment.sha256").read_bytes() != digest_key:
                raise ValueError("Public assignment checksum differs")
            if check_ratings:
                responses(folder, view, packets)
                requests(folder, ROOT / "requests", packets)
        if original and (view == "grounding" or (pilot and view == "flow")):
            archived = allocate(view, items, original=True)
            coverage(items, archived)
            name = "pre_repeat" if view == "flow" else "pre_grounding"
            inspect(view, archived, base / name, original=True)
        for i, packet in enumerate(packets):
            task = draw("reading", part, view, i)[:6]
            if task in tasks:
                raise ValueError("Reader collision across views")
            tasks.add(task)
            for row in packet:
                if row.ticket in tickets:
                    raise ValueError("Ticket collision across views")
                tickets.add(row.ticket)
                digest = sha256("\t".join(row.text).encode()).hexdigest()
                for owner in row.owners:
                    audit.append(
                        f"{view}\tp{i:02}\t{row.ticket}\t{owner.address}\t{','.join(owner.methods)}\t{digest}\n"
                    )
    destination = ROOT / "audit" / ("provisional" if pilot else "") / part
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "assignments.tsv").write_text("".join(audit), encoding="utf-8")
    print(
        part,
        "verified",
        len(tasks),
        "readers",
        len(tickets),
        "tickets",
        len(audit) - 1,
        "article assignments",
    )


def main() -> None:
    """Keep development runs separate from explicitly released material."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=(*DEVELOPMENT, "test", "reserve"))
    parser.add_argument(
        "--pilot", action="store_true", help="use provisional writer decisions"
    )
    parser.add_argument(
        "--released",
        action="store_true",
        help="use only after both held-out splits are released",
    )
    parser.add_argument(
        "--ratings", action="store_true", help="validate the final response files"
    )
    parser.add_argument(
        "--original",
        action="store_true",
        help="also verify archived development assignments",
    )
    args = parser.parse_args()
    if args.part in DEVELOPMENT and (args.released or args.ratings):
        parser.error("Use development packets without --released or --ratings")
    if args.part not in DEVELOPMENT and (
        not args.released or args.original or args.pilot
    ):
        parser.error("Final packets require --released without --original or --pilot")
    replay(
        args.part, pilot=args.pilot, check_ratings=args.ratings, original=args.original
    )


if __name__ == "__main__":
    main()
