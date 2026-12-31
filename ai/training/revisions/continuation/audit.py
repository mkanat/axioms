"""Check primary outcomes, replay visible prefixes and recount independent ballots."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from contextlib import ExitStack
from dataclasses import dataclass
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import mapped
from ai.training.revisions.continuation.live import Reader, write
from ai.training.revisions.continuation.novel import DRAFT, SCREEN, draft_text
from ai.training.revisions.continuation.prepare import ROOT
from ai.training.revisions.continuation.recount import MARK, Sample, Source, agree
from ai.training.revisions.continuation.tables import (
    ANSWER,
    MISSING,
    RECEIPT,
    Written,
    pad,
)

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.revisions.continuation.tables import Words

NAMES = ("base", "marked", "base_col", "marked_col")


@dataclass
class Counts:
    """Sufficient counters to check the registered outcomes."""

    n: int = 0
    n6: int = 0
    first: int = 0
    six: int = 0

    def observe(self, answer: Words, truth: Words) -> None:
        """Apply End only at its actual place."""
        self.n += 1
        self.n6 += bool(truth[5])
        self.first += answer[0] == truth[0]
        self.six += bool(truth[5]) and answer == truth

    def check(self, row: dict[str, str]) -> None:
        """Compare every numerator and denominator with the report."""
        for field in ("n", "n6", "first", "six"):
            agree(getattr(self, field), int(row[field]))


class Outcomes:
    """Independently identify every prefix at which the primary rule may change."""

    def __init__(self, ledger: Written) -> None:
        """Read method positions and prepare all denominators."""
        self.ledger = ledger
        self.indices = [39 + ledger.labels.index(method) for method in NAMES]
        self.results = {
            (group, method): Counts()
            for group in ("all", "offered", "visible", "first_visible")
            for method in NAMES
        }

    def compare(self, raw: Words, truth: Words, groups: list[str]) -> None:
        """Recover the four principal issued replies from their storage offsets."""
        offsets = [ANSWER.size * (raw[38] + raw[j]) for j in self.indices]
        if "offered" not in groups:
            agree(offsets[0], offsets[1])
            agree(offsets[2], offsets[3])
        for name, address in zip(NAMES, offsets, strict=True):
            reply = ANSWER.unpack_from(self.ledger.words, address)
            for group in groups:
                self.results[(group, name)].observe(reply, truth)

    def check(self, folder: Path) -> dict[str, int]:
        """Identify visible changes from the supplied inputs without alignment state."""
        n = 0
        for page in range(len(self.ledger.offsets) - 1):
            current, old = self.ledger.current.row(page), self.ledger.old.row(page)
            seen = set(old)
            exact = True
            for cut, last in enumerate(current, 1):
                groups = ["all"]
                raw = RECEIPT.unpack_from(self.ledger.claims, n * RECEIPT.size)
                if exact and (cut > len(old) or old[cut - 1] != last):
                    exact = False
                    groups.append("first_visible")
                if not exact:
                    groups.append("visible")
                agree(exact, raw[0] == 0)
                agree(last in seen, raw[6] > 0)
                offer = last not in seen and 1 <= raw[5] <= 6 and raw[14] > 0
                agree(offer, bool(raw[26] & 1))
                if offer:
                    groups.append("offered")
                truth = pad(current[cut : cut + 6])
                self.compare(raw, truth, groups)
                n += 1
        pending = set(self.results)
        with (folder / "results" / "scores.tsv").open(encoding="ascii") as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                key = (row["group"], row["rule"])
                if key in self.results:
                    self.results[key].check(row)
                    pending.remove(key)
        agree(pending, set())
        return {"primary_positions": n, "verified_scores": len(self.results)}


def spaced(size: int, limit: int) -> range:
    """Select a systematic subset, independent of reply and correctness."""
    interval = max(1, size // limit)
    return range(interval // 2, size, interval)


def replay(reader: Reader, x: Sample, known: int) -> int:
    """Give unknown terms alternate IDs, discarding all other held-out vocabulary."""
    renaming: dict[int, int] = {}

    def rename(words: Words) -> Words:
        return tuple(
            w
            if w < known or w == MISSING
            else renaming.setdefault(w, MARK - len(renaming) - 1)
            for w in words
        )

    result = reader.ask(rename(x.old), rename(x.prefix))
    agree(result.data, x.ticket.data)
    for name, issued in x.ticket.responses.items():
        agree(result.responses[name], rename(issued))
    return len(renaming)


def play_drafts(ledger: Written, reader: Reader, folder: Path) -> int:
    """Supply only the initial prompt, then replay one- and six-position writing."""
    packets = mapped(folder / "written" / "drafts")
    total = 0
    for i in spaced(len(packets) // DRAFT.size, 64):
        packet: tuple[int, ...] = DRAFT.unpack_from(packets, i * DRAFT.size)
        row, cut = ledger.locate(packet[0])
        prompt = ledger.current.row(row)[:cut]
        for method, name, stride in (
            (1, "base", 6),
            (3, "marked", 6),
            (9, "marked_col", 1),
            (12, "marked", 6),
        ):
            origin = row if method != 12 else packet[2]
            if origin != MISSING:
                draft = write(
                    reader, ledger.old.row(origin), prompt, name, (stride, 36)
                )
                agree(draft.words, draft_text(packet, method))
                agree(draft.stop, ("limit", "End", "abstain")[packet[3 + 38 * method]])
                total += 1
    return total


def verify(folder: Path) -> Counter[str]:
    """Reopen the live writer with training data alone."""
    ledger = Written(folder)
    totals = Counter(Outcomes(ledger).check(folder))
    source = Source(folder.parent / "train")
    with (folder.parent / "train" / "words").open("rb") as stream:
        known = sum(1 for _ in stream)
    cuts = set(spaced(ledger.offsets[-1], 2048))
    offers = mapped(folder / "written" / "issued6")
    cuts.update(
        SCREEN.unpack_from(offers, i * SCREEN.size)[0]
        for i in spaced(len(offers) // SCREEN.size, 1024)
    )
    with ExitStack() as stack:
        reader = Reader(stack, folder.parent)
        for i, n in enumerate(sorted(cuts)):
            row, cut = ledger.locate(n)
            x = Sample(
                ledger.old.row(row), ledger.current.row(row)[:cut], ledger.full(n)
            )
            totals["replayed"] += 1
            totals["new_ids"] += replay(reader, x, known) > 0
            if i % 3 == 0:
                source.audit(x)
        totals["drafts"] = play_drafts(ledger, reader, folder)
    totals.update(source.totals)
    return totals


def report(folder: Path) -> None:
    """Record the extent of verification. Any failed check raises an error."""
    totals = verify(folder)
    rows = ["check\tcount", *(f"{name}\t{n}" for name, n in sorted(totals.items()))]
    (folder / "results" / "audit.tsv").write_text(
        "\n".join(rows) + "\n", encoding="ascii"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=("dev", "test", "pilot"), default="dev")
    name = parser.parse_args().split
    report(ROOT / ("pilot/dev" if name == "pilot" else name))
