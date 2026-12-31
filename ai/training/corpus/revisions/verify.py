"""Check every published coordinate and measure differences by source metadata."""

from __future__ import annotations

import argparse
import hashlib
from array import array
from collections import Counter
from dataclasses import dataclass
from itertools import groupby
from operator import itemgetter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.articles.prepare import DEST as OLD
from ai.training.corpus.encyclopedia import split as partition
from ai.training.corpus.links.fetch import DEST as NEW
from ai.training.corpus.revisions.prepare import DEST, SPLITS

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

# Zero means that the page is absent. Other entries in this table give
# the first row plus two or a special value.
EMPTY = 1
USED = (1 << 32) - 1
DIGEST = 16
DATES = ("", "early", "buffer", "late")


def period(day: str) -> int:
    """Reserve three months around the 2023 release as a separate comparison."""
    if day < "2023-10-01":
        return 1
    if day < "2024-01-01":
        return 2
    return 3


def seal(prefix: bytes, body: bytes) -> bytes:
    """Check the page and revision together with the complete case-sensitive text."""
    return hashlib.sha256(prefix + body).digest()[:DIGEST]


@dataclass
class Later:
    """Compact independent directory to compare text across the two article orders."""

    first: array[int]
    when: bytearray
    proofs: bytearray
    pages: int
    rows: int

    def ensure(self, key: int) -> None:
        """Allow sparse page IDs and avoid per-page Python objects."""
        if key >= len(self.first):
            n = key + (1 << 18) - len(self.first)
            self.first.extend(array("I", [0]) * n)
            self.when.extend(bytes(n))

    def collect(
        self,
        pages: Iterable[str],
        text: Iterator[bytes],
        dates: Iterable[str],
        split: str,
    ) -> None:
        """Include every fresh paragraph, even if it has no partner."""
        for line, record in zip(pages, dates, strict=True):
            page, rev, _, _, a, b, _ = line.split("\t", 6)
            date_id, date_rev, day = record.rstrip().split("\t")
            i, start, stop = int(page), int(a), int(b)
            self.ensure(i)
            if (
                self.first[i]
                or partition(page) != split
                or start != self.rows
                or stop < start
                or (page, rev) != (date_id, date_rev)
            ):
                raise ValueError(f"Invalid later page {page}")
            self.pages += 1
            self.first[i] = EMPTY if start == stop else start + 2
            self.when[i] = period(day)
            prefix = f"{page}\t{rev}\t".encode()
            for _ in range(start, stop):
                body = next(text)
                if len(body) < 2 or body[-1] != 10:
                    raise ValueError(f"Invalid paragraph at {self.rows}")
                self.proofs.extend(seal(prefix, body))
            self.rows = stop
        if next(text, None) is not None:
            raise ValueError("Trailing new paragraphs")

    @classmethod
    def read(cls, split: str) -> Later:
        """Build from the three sequential streams. Labels stay unopened."""
        data = cls(array("I"), bytearray(), bytearray(), 0, 0)
        with (
            (NEW / f"{split}.pages").open(encoding="utf-8") as pages,
            (NEW / f"{split}.txt").open("rb") as text,
            (DEST / f"{split}.dates.tsv").open(encoding="ascii") as dates,
        ):
            data.collect(pages, text, dates, split)
        return data


class Record(NamedTuple):
    """A lead or pair with source IDs and case-preserving lines."""

    page: int
    old: int
    new: int
    x: bytes
    y: bytes
    proof: bytes


def rows(split: str, kind: str) -> Iterator[Record]:
    """Parse independently, requiring increasing old row numbers."""
    last = -1
    with (DEST / f"{split}.{kind}.tsv").open("rb") as records:
        for line in records:
            page, rev, a, b, x, y = line.split(b"\t")
            i = int(a)
            if i <= last or not x or len(y) < 2 or y[-1] != 10:
                raise ValueError("Invalid output line")
            last = i
            yield Record(
                int(page), i, int(b), x, y[:-1], seal(page + b"\t" + rev + b"\t", y)
            )


def groups(split: str) -> Iterator[tuple[int, list[Record]]]:
    """Read pages that have at least one matched paragraph."""
    for page, records in groupby(rows(split, "pairs"), itemgetter(0)):
        yield page, list(records)


def missing_ids(split: str) -> dict[int, str]:
    """Record each unpaired page exactly once."""
    result: dict[int, str] = {}
    with (DEST / f"{split}.missing.tsv").open(encoding="ascii") as file:
        for line in file:
            page, reason = line.rstrip().split("\t")
            if int(page) in result:
                raise ValueError("Repeated exclusion")
            result[int(page)] = reason
    return result


def verify_evidence(row: Record, line: str) -> None:
    """Check coverage, intervals and both margins on every published pair."""
    a, b, m, n, value, x, y = map(int, line.split("\t"))
    if (
        a != row.old
        or b != row.new
        or m != row.x.count(b" ") + 1
        or n != row.y.count(b" ") + 1
    ):
        raise ValueError(f"Invalid coordinates for {row.old}")
    if (
        value < max(x + 2, y + 2, 3)
        or 5 * value < max(m, n)
        or 3 * value > min(m, n)
        or min(x, y) < 0
    ):
        raise ValueError(f"Invalid evidence for {row.old}")


class Page(NamedTuple):
    """Paragraph coordinates in both versions of a complete article."""

    page: int
    first: int
    start: int
    paragraphs: list[bytes]

    def verify(self, row: Record, proofs: bytearray) -> None:
        """Require the original earlier text and the later signature including IDs."""
        j = row.new * DIGEST
        if (
            self.page != row.page
            or not self.first <= row.old < self.first + len(self.paragraphs)
            or row.new < self.start
            or row.x != self.paragraphs[row.old - self.first]
            or row.proof != proofs[j : j + DIGEST]
        ):
            raise ValueError(f"Inconsistent source for old paragraph {row.old}")

    def check_pair_rows(
        self, records: list[Record], evidence: Iterator[str], proofs: bytearray
    ) -> None:
        """Assert that later paragraphs, too, have at most one retained partner."""
        if len({row.new for row in records}) != len(records):
            raise ValueError(f"Duplicate partner on page {self.page}")
        for row in records:
            self.verify(row, proofs)
            verify_evidence(row, next(evidence))


class Totals:
    """Count rows by cohort and time period with exact denominators."""

    def __init__(self) -> None:
        """Separate article counts from paragraph counts."""
        self.sums: dict[tuple[str, int], Counter[str]] = {}
        self.items: Counter[str] = Counter()

    def add(self, kind: str, when: int, records: list[Record]) -> None:
        """Account separately for changes that disappear on folding case."""
        out = self.sums.setdefault((kind, when), Counter())
        out["pages"] += 1
        differences = 0
        for row in records:
            out["n"] += 1
            if row.x != row.y:
                differences += 1
                out["case_only"] += (
                    row.x.decode().casefold() == row.y.decode().casefold()
                )
        out["changed"] += differences
        out["changed_pages"] += differences > 0
        self.items[kind] += len(records)
        self.items[kind + "_equal"] += len(records) - differences

    def show(self) -> None:
        """Write a table of observations without predictions or text."""
        fields = ("pages", "changed_pages", "n", "changed", "case_only")
        print("cohort", "period", *fields, sep="\t")
        for (kind, when), row in sorted(self.sums.items()):
            print(kind, DATES[when], *(row[k] for k in fields), sep="\t")


def verify_shared(
    page: Page,
    lead: Record,
    recorded: list[Record],
    totals: Totals,
    later: Later,
) -> None:
    """Use position alone to check lead membership and count overlaps."""
    if (lead.old, lead.new) != (page.first, page.start):
        raise ValueError(f"Misaligned first position on page {page.page}")
    page.verify(lead, later.proofs)
    when = later.when[page.page]
    totals.add("leads", when, [lead])
    totals.items["old_rows_on_shared_pages"] += len(page.paragraphs)
    if recorded:
        totals.items["pages_with_pair"] += 1
        totals.add("pairs", when, recorded)
        for r in recorded:
            totals.items["pairs_also_leads"] += r.old == lead.old and r.new == lead.new
            totals.items["pairs_ordinal"] += (r.old - lead.old) == (r.new - lead.new)


def shared_pages(split: str, later: Later, totals: Totals) -> Iterator[Page]:
    """Seek neither stream. Verify all omitted pages against the source lists."""
    expected = missing_ids(split)
    earlier = Articles(split)
    totals.items.update(
        {
            "pages_2023": len(earlier),
            "pages_2026": later.pages,
            "paragraphs_2023": earlier.rows[-1],
            "paragraphs_2026": later.rows,
        }
    )
    with (OLD / f"{split}.txt").open("rb") as body:
        for n, code in enumerate(earlier.ids):
            if partition(str(code)) != split:
                raise ValueError(f"Wrong partition for {code}")
            later.ensure(code)
            new = later.first[code]
            later.first[code] = USED
            if new == USED:
                raise ValueError("Duplicate earlier article")
            a, b = earlier.offsets[n : n + 2]
            text = body.read(b - a)
            if not text.endswith(b"\n"):
                raise ValueError("Incomplete text")
            if new:
                totals.items["shared_ids"] += 1
            if new <= EMPTY:
                reason = "only_2023" if not new else "empty_2026"
                if expected.pop(code, None) != reason:
                    raise ValueError(f"Inconsistent exclusion {code}")
                totals.items[reason] += 1
                continue
            lines = text[:-1].split(b"\n")
            if len(lines) != earlier.rows[n + 1] - earlier.rows[n]:
                raise ValueError("Incorrect row boundary")
            yield Page(code, earlier.rows[n], new - 2, lines)
        if body.read(1):
            raise ValueError("Trailing text")
    if len(expected) != later.pages - totals.items["shared_ids"] or any(
        reason != "only_2026" or later.first[page] in {0, USED}
        for page, reason in expected.items()
    ):
        raise ValueError("Incomplete exclusion list")
    totals.items["only_2026"] = len(expected)


def verify(split: str) -> Totals:
    """Cross-check every alignment and the recorded membership denominators."""
    later = Later.read(split)
    totals = Totals()
    leads = rows(split, "leads")
    paired = groups(split)
    current = next(paired, None)
    with (DEST / f"{split}.evidence.tsv").open(encoding="ascii") as evidence:
        for page in shared_pages(split, later, totals):
            record = next(leads)
            actual: list[Record] = []
            if current and current[0] == page.page:
                actual = current[1]
                current = next(paired, None)
            page.check_pair_rows(actual, evidence, later.proofs)
            verify_shared(page, record, actual, totals, later)
        if current or next(leads, None) or next(evidence, None):
            raise ValueError("Additional output rows")
    with (DEST / f"{split}.counts.tsv").open(encoding="ascii") as file:
        expected = {k: int(v) for k, v in map(str.split, file)}
    for name, n in totals.items.items():
        if expected[name] != n:
            raise ValueError(f"Wrong {name}")
    return totals


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    verify(parser.parse_args().split).show()
