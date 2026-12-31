"""Recreate entire donor paragraphs and try all two-flank placements directly."""

from __future__ import annotations

import argparse
from bisect import bisect_left, bisect_right
from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.combined.checks.report import CHARACTERISTICS, numbers, rows
from ai.training.prose.combined.checks.run import Trial

if TYPE_CHECKING:
    from ai.training.prose.combined.checks.report import Row, Seq


def pieces(s: Seq) -> set[Seq]:
    """Include every contiguous subspan of a paragraph up to five positions."""
    return {
        s[i : i + k]
        for k in range(1, 6)
        for i in range(len(s) + 1 - k)
        if 0 not in s[i : i + k]
    }


def contains(s: Seq, t: Seq) -> bool:
    """Require every Mass of a consecutive occurrence."""
    return any(w == t[0] and s[i : i + len(t)] == t for i, w in enumerate(s))


class Move(NamedTuple):
    """Define the exchange actually made by the writer."""

    h: int
    x: Seq
    y: Seq

    @property
    def shift(self) -> int:
        """Use one bit for each comparison of lengths."""
        i, j = len(self.x), len(self.y)
        return 1 if i > j else 2 if i == j else 4


class Receiver(NamedTuple):
    """Describe the visible article at the instant of the decision."""

    prior: Seq
    all_words: Seq
    forecast: Seq


class Site(NamedTuple):
    """Retain the left portion of the donor before C and up to 17 positions after it."""

    previous: Seq
    future: Seq
    separate: bool


def exhaustive(
    article: Receiver, original: Move, matched: list[Site]
) -> dict[str, int]:
    """Try every nonempty recipient interval ending before the horizon."""
    found = dict.fromkeys(CHARACTERISTICS, 0)
    visible = pieces(article.all_words)
    before = pieces(article.prior)
    for first, end in combinations(range(6), 2):
        candidate = article.forecast[first:end]
        if candidate not in visible:
            continue
        left = article.forecast[:first]
        right = article.forecast[end:]
        for s in matched:
            if s.future[:first] != left:
                continue
            for count in range(1, 6):
                stem = first + count
                if s.future[stem : stem + len(right)] != right:
                    continue
                y = s.future[first:stem]
                if candidate == y:
                    raise ValueError("The target itself occurred")
                change = Move(first, candidate, y).shift
                found["any"] |= change
                if not s.separate:
                    continue
                found["other"] |= change
                if y[0] != candidate[0] and y[-1] != candidate[-1]:
                    found["trimmed"] |= change
                recurrence = candidate in before and contains(s.previous, y)
                found["recurs"] |= change * recurrence
                if first != original.h or candidate != original.x:
                    continue
                found["same"] |= change
                if y == original.y:
                    continue
                found["different"] |= change
                if recurrence:
                    found["learned"] |= change
    return found


def extension(r: Row, s: Site, x: Move, actual: Seq) -> None:
    """Splice complete strings first and only then stop at twelve."""
    changed = s.future[: x.h] + x.x + s.future[x.h + len(x.y) :]
    raw = changed[:6] + s.future[6:]
    expected = (*actual, *([0] * 12))[:12]
    if int(r["available"]) != min(12, len(actual)):
        raise ValueError("Wrong author length")
    for k, reply in (("literal", s.future), ("moved", changed), ("unshifted", raw)):
        words = (*reply, *([0] * 12))[:12]
        equal = next(
            (j for j, (a, b) in enumerate(zip(expected, words, strict=True)) if a != b),
            12,
        )
        if (
            equal != int(r[k + "_equal"])
            or int(r[k + "_size"]) != min(12, len(reply))
            or int(r[k + "_seventh"])
            != int(len(reply) >= 6 and words[6] == expected[6])
        ):
            raise ValueError((r, k, reply, actual))
    if int(r["exact"]) != int(changed[:6] == actual[:6]):
        raise ValueError("Incorrect six")


class Check:
    """Use only integer positions and the original training occurrences."""

    def __init__(self, t: Trial) -> None:
        """Read the common physical positions with no C++ helpers."""
        index = t.home / "links" / "index"
        self.text = numbers(index / "text")
        self.starts = numbers(index / "starts")
        self.pages = numbers(t.home / "prose" / "train" / "pages")
        self.counts = numbers(index / "counts")
        self.posts = numbers(index / "positions")
        self.target = numbers(t.inputs / "text")
        self.rows = numbers(t.inputs / "starts")
        self.articles = numbers(t.inputs / "pages")
        moves = numbers(t.home / "prose" / "returns" / f"{t.split}.one.all")
        self.cuts = moves[::28]
        self.locations = moves[2::28]
        self.all = t.pilot
        self.checks = self.examined = self.sites = 0

    def witnesses(self, c: Seq) -> memoryview[int]:
        """Count all occurrences of the observed triple, in positional order."""
        a, b, w = c
        begin, end = self.counts[w : w + 2]

        def predecessors(pos: int) -> tuple[int, int]:
            return self.text[pos - 1], self.text[pos - 2]

        start = bisect_left(self.posts, (b, a), begin, end, key=predecessors)
        stop = bisect_right(self.posts, (b, a), start, end, key=predecessors)
        return self.posts[start:stop]

    def site(self, pos: int, page: int) -> Site:
        """Identify early and late boundaries from the complete paragraph."""
        i = bisect_right(self.starts, pos) - 1
        first = self.starts[i]
        last = min(self.starts[i + 1] - 1, pos + 18)
        return Site(
            tuple(self.text[first : pos - 2]),
            tuple(self.text[pos + 1 : last]),
            self.pages[i] != page,
        )

    def exchange(self, r: Row, answer: Seq, record: Site) -> Move:
        """Reconstruct the full X before comparing the six or the next six."""
        n, i = int(r["cut"]), int(r["row"])
        h, w, v = (int(r[z]) for z in ("h", "w", "v"))
        start = self.rows[i]
        stop = n + i + 3
        if r["source"] == "rest":
            x = answer[h : h + w]
        else:
            j = 0
            if r["source"] == "confirmed":
                k = bisect_left(self.cuts, n)
                if k == len(self.cuts) or self.cuts[k] != n:
                    raise ValueError("Missing original transfer")
                j = self.locations[k]
            x = tuple(self.target[start + j : start + j + w])
        y = record.future[h : h + v]
        actual = tuple(self.target[stop : min(self.rows[i + 1] - 1, stop + 12)])
        exchange = Move(h, x, y)
        if (record.future[:h] + x + record.future[h + v :])[:6] != answer:
            raise ValueError("Different movement")
        extension(r, record, exchange, actual)
        return exchange

    def item(self, r: Row, answer: Seq) -> None:
        """Verify the actual donor in every case and enumerate a predictable sample."""
        n, i, p = (int(r[x]) for x in ("cut", "row", "donor"))
        stop = n + i + 3
        a = self.rows[bisect_left(self.articles, self.articles[i])]
        start = self.rows[i]
        c = tuple(self.target[stop - 3 : stop])
        if tuple(self.text[p - 2 : p + 1]) != c:
            raise ValueError("Donor triple mismatch")
        page = self.pages[bisect_right(self.starts, p) - 1]
        record = self.site(p, page)
        exchange = self.exchange(r, answer, record)
        self.checks += 1
        hits = self.witnesses(c)
        if len(hits) != int(r["visits"]):
            raise ValueError("Missed opportunities")
        if not self.all and len(hits) > 128 and n % (67 if len(hits) <= 1024 else 1021):
            return
        prompt = Receiver(
            tuple(self.target[start : stop - 3]), tuple(self.target[a:stop]), answer
        )
        evidence = dict.fromkeys(CHARACTERISTICS, 0)
        for i in range(0, len(hits), 128):
            alternatives = [self.site(s, page) for s in hits[i : i + 128]]
            for key, mask in exhaustive(prompt, exchange, alternatives).items():
                evidence[key] |= mask
        if any(int(r[k]) != m for k, m in evidence.items()):
            raise ValueError((r, evidence))
        self.examined += 1
        self.sites += len(hits)


def verify(t: Trial) -> None:
    """Recheck all proposals on the pilot and every recorded move on the full split."""
    data = Check(t)
    events = numbers(t.work / "novel")
    for j, r in enumerate(rows(t.work / "flanks.tsv")):
        if events[10 * j] != int(r["cut"]):
            raise ValueError("Missing exchange")
        data.item(r, tuple(events[10 * j + 4 : 10 * j + 10]))
    if data.checks * 10 != len(events):
        raise ValueError("Lost placements")
    msg = f"{data.checks} original exchanges, {data.examined} exhaustive checks, {data.sites} sites"
    print(msg)
    (t.work / "manual.log").write_text(msg + "\n", encoding="ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    verify(Trial(args.split, args.pilot))
