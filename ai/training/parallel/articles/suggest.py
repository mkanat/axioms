"""Try the frozen paragraph procedures with text supplied on standard input."""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from collections import Counter
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING, cast

from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.articles.prepare import DEST
from ai.training.corpus.encyclopedia import tokenize
from ai.training.parallel.articles import placements, positions
from ai.training.parallel.articles.adapt import local, second
from ai.training.parallel.articles.choices import requests
from ai.training.parallel.articles.endings import predict as complete
from ai.training.parallel.articles.feedback.revisit import RULES, Output
from ai.training.parallel.articles.gaps import Seed
from ai.training.parallel.articles.history.donor import donors
from ai.training.parallel.articles.history.select import best
from ai.training.parallel.articles.live.direct import display
from ai.training.parallel.articles.origins import (
    HISTORY,
    MAX_PREFIX,
    OUT,
    SUFFIX,
    Prompt,
    aligned,
    eligible,
    match,
)
from ai.training.parallel.articles.propose import alone, slots

if TYPE_CHECKING:
    from collections.abc import Generator

    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.adapt import Move, Reading
    from ai.training.parallel.articles.gaps import Probe


def prompt(text: str, *, broader: bool = False) -> tuple[Prompt, dict[int, Row]]:
    """Keep one paragraph per nonblank line and expose the final line as typed."""
    rows = [tuple(tokenize(x).split()) for x in text.splitlines() if x.strip()]
    if len(rows) < 2:
        raise ValueError(
            "Supply one earlier paragraph per line, then the partial opening"
        )
    if not 4 <= len(rows[-1]) <= MAX_PREFIX:
        raise ValueError(f"The last line must have 4 to {MAX_PREFIX} positions")
    start = max(0, len(rows) - 1 - HISTORY)
    selected = next(
        (
            q
            for q in eligible("prompt", start, rows[start:], Counter())
            if q.key() == (len(rows) - 1, len(rows[-1]))
        ),
        None,
    )
    earlier = dict(enumerate(rows[start:-1], start))
    if selected is None and broader:
        fallback = Prompt("prompt", len(rows) - 1, rows[-1], -1, (), ())
        candidates = donors(fallback, earlier)
        if candidates:
            selected = max(candidates, key=lambda c: c.suffix).prompt
        else:
            raise ValueError("No earlier opening has the same three final positions")
    if selected is None:
        raise ValueError(
            "No earlier paragraph meets the alignment and recurrence conditions at this cut"
        )
    return selected, earlier


def eligible_order(start: Row, earlier: dict[int, Row]) -> bool:
    """Test every matching cut for the additional ordered alignment criterion."""
    for row in earlier.values():
        for n in range(4, min(MAX_PREFIX, len(row)) + 1):
            if row[n - SUFFIX : n] != start[-SUFFIX:]:
                continue
            size = len(aligned(row[:n], start))
            if size >= 5 and 2 * size >= max(n, len(start)):
                return True
    return False


def witness(
    probe: Probe, obs: Reading, level: int, train: Articles
) -> dict[str, object]:
    """Give a traceable example of the exact frame used to support a spelling."""
    near = probe.opposite if level & 1 else ()
    width = 2 if level & 2 else 1
    if probe.direction > 0:
        sample = (*near, *probe.fixed, obs.term, *probe.outside[:width])
    else:
        sample = (*probe.outside[-width:], obs.term, *probe.fixed, *near)
    page, r, j = obs.first
    return {
        "placement": " ".join(sample),
        "pages": obs.pages,
        "term_page_total": obs.total,
        "training_article": train.at(page).page,
        "training_row": r,
        "first_word_position": j,
    }


def detail(move: Move, train: Articles) -> dict[str, object]:
    """Return the evidence that would be lost when keeping the original word."""
    return {
        "old": witness(move.gap.before, move.old, move.level, train),
        "new": witness(move.gap.after, move.new, move.level, train),
        "excluded_paragraphs_contain": " ".join(move.gap.before.omit),
        "crossed_placement_found": move.crossed,
    }


def external(base: Seed, chosen: Seed) -> dict[str, object]:
    """Read the two training tables for this prompt without writing to any split."""
    OUT.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=OUT) as stage:
        folder = Path(stage)
        standalone = folder / "local"
        positions.count(standalone, requests(base.q))
        projected = local(base, positions.read(standalone))
        probes = sorted(
            {p.line() for c in chosen.explore() for p in (c.before, c.after)}
        )
        if probes:
            (folder / "keys").write_text("\n".join(probes) + "\n", encoding="utf-8")
            paths = [s.directory for s in shards()]
            placements.search(folder, paths, DEST / "locations" / "train" / "rows")
            placements.collect(folder, len(paths))
            train = Articles("train")
            updates, moves = second(chosen, placements.read(folder), train)
            revised = updates["two"]
            evidence = detail(moves["two"], train) if "two" in moves else None
        else:
            revised = chosen.answer
            evidence = None
        return {
            "projected": " ".join(projected["projected"]),
            "reciprocal": " ".join(revised),
            "second_transfer": evidence,
        }


def suggest(
    text: str,
    *,
    training: bool = False,
    direct: bool = False,
    feedback: bool = False,
    broader: bool = False,
) -> dict[str, object]:
    """Expose both the source of a transfer and the final stopping positions."""
    try:
        q, earlier = prompt(text, broader=broader)
    except ValueError as error:
        rows = [line for line in text.splitlines() if line.strip()]
        if not direct or not rows:
            raise
        opening = tuple(tokenize(rows[-1]).split())
        fallback = display(opening)
        fallback["confirmed"] = fallback["whole12"]
        if training:
            fallback["together"] = fallback["whole12"]
        return {
            "opening": " ".join(opening),
            "earlier_rows_skipped": str(error),
            **fallback,
        }
    positions_seen = slots(q)
    alternatives = alone(q, positions_seen)
    base = Seed(q, alternatives["reuse"])
    candidates = donors(q, earlier)
    top, answer = best(candidates)
    chosen = Seed(top.prompt, answer)
    report: dict[str, object] = {
        "opening": " ".join(q.start),
        "recurrence": match(q.start, q.old, q.tail, q.previous) is not None,
        "ordered": eligible_order(q.start, earlier),
        "original_paragraph": q.previous + 1,
        "original_cut": len(q.old),
        "seen_again": [
            {
                "old": " ".join(s.old),
                "new": " ".join(s.new),
                "repeated": " ".join(s.source()),
                "position_after_cut": s.start + 1,
            }
            for s in positions_seen
        ],
        "copy": " ".join(alternatives["copy"]),
        "reuse": " ".join(base.answer),
        "split": " ".join(alternatives["split"]),
        "single": " ".join(max(candidates, key=lambda c: c.suffix).reuse),
        "selected_paragraph": chosen.q.previous + 1,
        "agreement": " ".join(answer),
        "through_end": " ".join(complete(q, earlier)["vote_both"]),
    }
    if feedback:
        outcomes = Output.make(q, earlier)
        report["feedback"] = {
            name: {
                "answer": " ".join(entry.answer),
                "revisions": entry.revisions,
                "sources": [
                    {"from_position": i + 1, "paragraph": p + 1}
                    for i, p in entry.changes
                ],
            }
            for name, entry in outcomes.runs.items()
        }
    if training:
        report.update(external(base, chosen))
    if direct:
        revised = tuple(str(report["reciprocal"]).split()) if training else ()
        report.update(display(q.start, chosen.answer, top.suffix, revised))
    return report


@contextmanager
def messages() -> Generator[None]:
    """Keep Python and native progress messages on stderr while running the CLI."""
    sys.stdout.flush()
    descriptor = sys.stdout.fileno()
    saved = os.dup(descriptor)
    try:
        os.dup2(sys.stderr.fileno(), descriptor)
        yield
    finally:
        sys.stdout.flush()
        os.dup2(saved, descriptor)
        os.close(saved)


def view(result: dict[str, object], item: str | None) -> str:
    """Extract one answer or preserve the entire derivation."""
    if item is None:
        return json.dumps(result, indent=2, ensure_ascii=False)
    if item in RULES and "feedback" in result:
        outputs = cast("dict[str,dict[str,object]]", result["feedback"])
        return str(outputs[item]["answer"])
    if item in result:
        return str(result[item])
    raise ValueError("This procedure needs an aligned earlier paragraph")


def main() -> None:
    """Read a prompt from standard input and return one completion or the evidence."""
    direct_names = ("greedy12", "whole12", "confirmed", "together")
    training_names = ("reciprocal", "projected", "together")
    names = tuple(
        dict.fromkeys(
            (
                "agreement",
                "single",
                "copy",
                "reuse",
                "split",
                "through_end",
                *RULES,
                *training_names,
                *direct_names,
            )
        )
    )
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--training",
        action="store_true",
        help="Use training positions to test a reciprocal transfer",
    )
    cli.add_argument(
        "--direct",
        action="store_true",
        help="Also use direct answers from the prepared training index, including on one-line openings",
    )
    cli.add_argument(
        "--broader",
        action="store_true",
        help="Allow earlier paragraphs matching the last three positions without the recurrence requirement",
    )
    cli.add_argument(
        "--feedback",
        action="store_true",
        help="Realign after appending generated tokens",
    )
    cli.add_argument(
        "--emit",
        choices=names,
        help="Print the selected token sequence alone, enabling the required readers",
    )
    settings = cli.parse_args()
    try:
        with messages():
            item = settings.emit
            result = suggest(
                sys.stdin.read(),
                training=settings.training or item in training_names,
                direct=settings.direct or item in direct_names,
                feedback=settings.feedback or item in RULES,
                broader=settings.broader,
            )
        print(view(result, item))
    except ValueError as error:
        cli.error(str(error))
    except FileNotFoundError as error:
        cli.error(
            f"The training readers require the prepared article index and g++. {error}"
        )


if __name__ == "__main__":
    main()
