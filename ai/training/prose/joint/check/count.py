"""Independently compare all primary edits, their evidence of novelty and page-level effects."""

from __future__ import annotations

import argparse
import csv
from bisect import bisect_right
from collections import defaultdict
from dataclasses import dataclass

from ai.training.prose.joint.check.collect import PRIMARY, SAMPLE, Corpus, words


@dataclass(slots=True)
class Page:
    """Count all positions first. Apply decisions as corrections to the old count."""

    n: int = 0
    before: int = 0
    issued: int = 0
    changed: int = 0
    gain: int = 0
    loss: int = 0

    def original(self, n: int, hits: int) -> None:
        """Accumulate a paragraph or subset of one."""
        self.n += n
        self.before += hits

    def issue(self, reference: int, old: int, new: int) -> None:
        """Keep decisions identical to the old choice separate from changes."""
        self.issued += 1
        if old != new:
            self.changed += 1
            self.gain += new == reference
            self.loss += old == reference


class Group(defaultdict[int, Page]):
    """Aggregate individual pages, preserving both directions."""

    def __init__(self) -> None:
        """Start with no requests."""
        super().__init__(Page)

    def summary(self) -> tuple[int, ...]:
        """Supply counts in the report's column order."""
        rows = self.values()
        before = sum(p.before for p in rows)
        gain = sum(p.gain for p in rows)
        loss = sum(p.loss for p in rows)
        d = [p.gain - p.loss for p in rows]
        return (
            len(rows),
            sum(p.n for p in rows),
            sum(p.issued for p in rows),
            sum(p.changed for p in rows),
            before,
            before + gain - loss,
            gain,
            loss,
            sum(x > 0 for x in d),
            sum(x < 0 for x in d),
            max([0, *d]),
            min([0, *d]),
        )


class Counts:
    """Compute transparent first-position results from the recorded training sites."""

    def __init__(self, source: Corpus) -> None:
        """Open text, labels and newly reconstructed replies."""
        self.data = source
        self.old = words(source.work / "original")
        self.pages = words(source.prose / source.split / "pages")
        self.letters = (source.prose / source.split / "letters").read_bytes()
        screen = words(source.prose / "overlap" / f"{source.split}.rows")
        self.clear = [
            not (a or b) for a, b in zip(screen[::2], screen[1::2], strict=True)
        ]
        self.counts: dict[str, Group] = defaultdict(Group)

    def broad(self) -> None:
        """Count first-position hits by ordinary, screened, lexical and unseen subsets."""
        seq, prior, one = self.data.text, self.old, self.data.one
        for row, page in enumerate(self.pages):
            start, stop = self.data.first[row : row + 2]
            hits = alpha = alpha_hits = fresh = fresh_hits = 0
            for i in range(start, stop):
                truth = seq[i + row + 3]
                hit = truth == prior[i]
                hits += hit
                if self.letters[truth]:
                    alpha += 1
                    alpha_hits += hit
                if truth and i >= start + 4 and one[8 * (i + 1)] < 6:
                    fresh += 1
                    fresh_hits += hit
            self.counts["all"][page].original(stop - start, hits)
            if self.clear[row]:
                self.counts["clear_all"][page].original(stop - start, hits)
            if alpha:
                self.counts["alphabetic_all"][page].original(alpha, alpha_hits)
            if fresh:
                self.counts["new_actual_all"][page].original(fresh, fresh_hits)

    def account(self, n: int, new: int, author_width: int, issued_width: int) -> None:
        """Separate the author's unattested continuation from the writer's."""
        row = bisect_right(self.data.first, n) - 1
        page = self.pages[row]
        old = self.old[n]
        w = self.data.one[8 * n]
        prefix, truth = self.data.opening(n)
        broad = ["all"]
        groups = ["issued"]
        if self.clear[row]:
            broad.append("clear_all")
            groups.append("issued_clear")
        if self.letters[truth]:
            broad.append("alphabetic_all")
            groups.append("alphabetic")
        if len(prefix) >= 5 and truth and author_width < 6:
            broad.append("new_actual_all")
            groups.append("author_new")
        if len(prefix) >= 5 and new and issued_width < 6:
            groups.append("proposal_new")
            if truth and self.clear[row]:
                groups.append("proposal_new_clear")
        if new and w and issued_width <= w:
            groups.append("proposal_outside_ending")
            if self.letters[new]:
                groups.append("outside_ending_word")
            if truth and self.clear[row]:
                groups.append("outside_ending_clear")
        if page not in self.counts["first_issued"]:
            groups.append("first_issued")
        if old != new and page not in self.counts["first_change"]:
            groups.append("first_change")
        for label in broad:
            self.counts[label][page].issue(truth, old, new)
        for label in groups:
            aggregate = self.counts[label][page]
            aggregate.original(1, old == truth)
            aggregate.issue(truth, old, new)

    def edits(self) -> None:
        """Verify every proposed six or earlier End and require all changes in order."""
        scratch = self.data.work
        raw = (self.data.ledger / f"{self.data.split}.primary").read_bytes()
        ledger = PRIMARY.iter_unpack(raw)
        sites = words(scratch / "active")
        selected = words(scratch / "selected")
        skip = (scratch / "sample").stat().st_size // SAMPLE.size
        widths = iter((scratch / "widths").read_bytes()[skip:])
        if len(selected) != 6 * len(sites):
            raise ValueError("Missing proposals")
        for j, n in enumerate(sites):
            proposal = tuple(selected[j * 6 : j * 6 + 6])
            actual = next(widths)
            _, truth = self.data.opening(n)
            if truth and actual != min(7, self.data.one[8 * (n + 1)]):
                raise ValueError(f"Wrong independent author width at {n}")
            if self.old[n] != proposal[0]:
                if next(ledger) != (n, *proposal):
                    raise ValueError(f"Wrong filed proposal at {n}")
                issued = next(widths)
            else:
                # There is a direct witness after the entire W-ending.
                # No W+1 ending exists before it by definition of W.
                issued = self.data.one[n * 8] + 1
            if proposal[0] and issued < 2:
                raise ValueError(f"Unwitnessed adjacent pair at {n}")
            self.account(n, proposal[0], actual, issued)
        if next(ledger, None) is not None or next(widths, None) is not None:
            raise ValueError("Extra records")

    def compare(self) -> None:
        """Verify all included report fields and primary page rows."""
        totals = {group: counts.summary() for group, counts in self.counts.items()}
        with (self.data.stats / "report").open(encoding="utf-8") as stream:
            for group, rule, *values in csv.reader(stream, delimiter="\t"):
                if (
                    rule == "filed"
                    and group in totals
                    and totals.pop(group) != tuple(map(int, values))
                ):
                    raise ValueError(f"Different totals in {group}")
        if totals:
            raise ValueError(f"Unreported totals in {list(totals)}")
        active = {
            page: (e.n, e.issued, e.changed, e.gain, e.loss)
            for page, e in self.counts["all"].items()
            if e.issued
        }
        with (self.data.stats / "pages").open(encoding="utf-8") as stream:
            for key, rule, *values in csv.reader(stream, delimiter="\t"):
                if rule == "primary" and active.pop(int(key)) != tuple(
                    map(int, values)
                ):
                    raise ValueError(f"Different counts for page {key}")
        if active:
            raise ValueError("Missing article counts")
        print(len(self.counts), "report groups and all primary article counts verified")
        for key in (
            "all",
            "issued",
            "author_new",
            "proposal_new",
            "proposal_outside_ending",
        ):
            if key in self.counts:
                print(key, *self.counts[key].summary())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=("pilot", "dev", "test"))
    audit = Counts(Corpus(parser.parse_args().dataset))
    audit.broad()
    audit.edits()
    audit.compare()
