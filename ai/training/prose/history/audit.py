"""Replay local ballots, exposure and changes of origin by direct scans."""

from __future__ import annotations

import argparse
import mmap
from bisect import bisect_left, bisect_right
from collections import Counter
from functools import cached_property
from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.history import extras
from ai.training.prose.history.columns import METHODS, Columns
from ai.training.prose.history.live import FALLBACK, SIX_FALLBACK, complete
from ai.training.prose.history.run import workspace
from ai.training.prose.literal.audit import SILENT, Reply, count, mode
from ai.training.prose.run import home

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.literal.audit import Words


def data(path: Path) -> memoryview[int]:
    """Keep large integer tables on disk and consult only requested positions."""
    if not path.stat().st_size:
        return memoryview(b"").cast("I")
    with path.open("rb") as stream:
        return memoryview(mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ)).cast(
            "I"
        )


class Window(NamedTuple):
    """A contiguous visible piece with real paragraph boundaries."""

    words: memoryview[int]
    starts: memoryview[int]
    first: int
    stop: int

    def match(self, cue: Words, need: int) -> tuple[int, Words]:
        """Find matching suffixes and require all subsequent requested positions."""
        sites: list[int] = []
        best = 0
        for p in range(self.first, self.stop):
            if self.words[p] != cue[-1]:
                continue
            if p + need >= self.stop and 0 not in self.words[p + 1 : self.stop]:
                continue
            width = 1
            while width < len(cue) and self.words[p - width] == cue[-width - 1]:
                width += 1
            if width > best:
                best = width
                sites.clear()
            if width == best:
                sites.append(p)
        return best, tuple(sites)

    def full(self, cue: Words) -> Reply:
        """Take the complete whole and column ballots at actual positions."""
        width, sites = self.match(cue, 6)
        if not sites:
            return SILENT.choice
        rows = len({bisect_right(self.starts, p) for p in sites})
        return count(self.words, sites, width, rows)

    def short(self, cue: Words) -> tuple[int, int]:
        """Allow every site with just one subsequent visible Mass."""
        width, sites = self.match(cue, 1)
        if not sites:
            return 0, 0
        i, _, _ = mode([self.words[p + 1] for p in sites])
        return width, sites[i]

    def second(self, initial: Words) -> Words:
        """Rebuild a forward change of origin by scanning each emitted opening."""
        best: Words = ()
        for j in range(3, 6):
            if not initial[j - 1]:
                break
            width, sites = self.match(initial[:j], 6 - j)
            if not 2 <= width < j or (best and width < best[1]):
                continue
            live = sites
            votes = 0
            for offset in range(1, 7 - j):
                column = [self.words[p + offset] for p in live]
                pos, n, _ = mode(column)
                if offset == 1:
                    votes = n
                live = tuple(
                    p for p, x in zip(live, column, strict=True) if x == column[pos]
                )
                if not column[pos]:
                    break
            best = (live[0], width, j, len(sites), votes, 0)
        return best


def tail(text: memoryview[int], p: int) -> Words:
    """Return up to six positions from the requested witness."""
    if not p:
        return (0,) * 6
    words = tuple(text[p + 1 : p + 7])
    if 0 in words:
        words = words[: words.index(0)]
    return words + (0,) * (6 - len(words))


class GapCheck:
    """Rank every eligible replacement without looking up any matching index."""

    def __init__(self, window: Window, proposal: Words, letters: bytes) -> None:
        """Collect every alphabetic occurrence with two real adjacent positions."""
        self.text = window.words
        self.stop = window.stop
        self.proposed = proposal
        self.letters = letters
        self.positions = [
            p
            for p in range(window.first + 1, window.stop - 1)
            if self.text[p - 1] and self.text[p + 1] and letters[self.text[p]]
        ]
        self.seen = self.text[window.first : window.stop]

    def surrounding(
        self, i: int, p: int, *, left: bool, right: bool
    ) -> tuple[int, int]:
        """Count consecutive agreements on each of the requested sides."""
        a = b = 0
        if left:
            while a < i and self.proposed[i - 1 - a] == self.text[p - 1 - a]:
                a += 1
        if right:
            while (
                i + b + 1 < len(self.proposed)
                and p + b + 1 < self.stop
                and self.proposed[i + b + 1]
                and self.proposed[i + b + 1] == self.text[p + b + 1]
            ):
                b += 1
        return a, b

    def single(self, i: int, *, left: bool) -> int:
        """Discard one side but keep the selected placement."""
        rank = [
            sum(self.surrounding(i, p, left=left, right=not left))
            for p in self.positions
        ]
        best = max(rank)
        eligible = [p for p, n in zip(self.positions, rank, strict=True) if n == best]
        k, _, _ = mode([self.text[p] for p in eligible])
        return eligible[k]

    def ballot(self) -> Words:
        """Compare placement, strongest context, winner and both controls."""
        top: Words = ()
        sites: list[int] = []
        for i in range(len(self.proposed) - 6, len(self.proposed) - 1):
            if not self.proposed[i + 1]:
                break
            x = self.proposed[i]
            if not self.letters[x] or x in self.seen:
                continue
            for p in self.positions:
                if (
                    self.proposed[i - 1] != self.text[p - 1]
                    or self.proposed[i + 1] != self.text[p + 1]
                ):
                    continue
                a, b = self.surrounding(i, p, left=True, right=True)
                rank = (a + b, min(a, b), a, -i)
                if rank > top:
                    top = rank
                    sites.clear()
                if rank == top:
                    sites.append(p)
        if not top:
            return ()
        size, _, left, offset = top
        k, votes, _ = mode([self.text[p] for p in sites])
        return (
            6 - len(self.proposed) - offset,
            sites[k],
            left,
            size - left,
            len(sites),
            votes,
            sum(x == self.text[sites[k]] for x in self.seen),
            self.single(-offset, left=True),
            self.single(-offset, left=False),
        )

    def placement(self, rule: int, allowed: set[int]) -> Words:
        """Count the two-sided witnesses at the permitted positions only."""
        counts = Counter(self.seen)
        voters: dict[Words, list[int]] = {}
        for k in allowed:
            i = len(self.proposed) - 6 + k
            if counts[self.proposed[i]]:
                continue
            for p in self.positions:
                if rule == 5 and counts[self.text[p]] < 2:
                    continue
                left, right = self.surrounding(i, p, left=True, right=True)
                if not left or not right or (rule == 7 and left <= k):
                    continue
                order = (
                    (left, right, 0, -k)
                    if rule == 6
                    else (left + right, min(left, right), left, -k)
                )
                voters.setdefault(order, []).append(p)
        if not voters:
            return ()
        best = max(voters)
        sites = voters[best]
        winner, _, _ = mode([self.text[p] for p in sites])
        p = sites[winner]
        if counts[self.text[p]] < 2:
            return ()
        k = -best[3]
        return (
            k,
            p,
            *self.surrounding(len(self.proposed) - 6 + k, p, left=True, right=True),
        )


def variations(panel: list[Words], reply: Words, letters: bytes) -> dict[int, set[int]]:
    """Try all actual variants while holding each required set of positions."""
    slots = [k for k in range(5) if reply[k + 1] and letters[reply[k]]]
    strict: set[int] = set()
    left: set[int] = set()
    right: set[int] = set()
    pair: set[int] = set()
    for k in slots:
        required = {k + 1} | ({k - 1} if k else set())
        for row in panel:
            if row[k] == reply[k] or not letters[row[k]]:
                continue
            differences = {j for j in range(6) if reply[j] != row[j]}
            if required.intersection(differences):
                continue
            pair.add(k)
            if min(differences) == k:
                left.add(k)
            if max(differences) == k:
                right.add(k)
            if differences == {k}:
                strict.add(k)
    shifted = {slots[(slots.index(k) + 1) % len(slots)] for k in strict}
    return {0: strict, 8: left, 9: right, 10: pair, 11: shifted}


class Links:
    """Rebuild article links with literal prefix sets and direct membership."""

    def __init__(
        self, sources: tuple[Window, ...], counts: memoryview[int], flags: bytes
    ) -> None:
        """Use rows already checked for boundaries and availability."""
        self.sources = sources
        self.counts = counts
        self.letters = flags
        self.tokens = [set(s.words[s.first : s.stop]) - {0} for s in sources]

    def evidence(self, text: Words) -> Words:
        """Longest matched initials, separate Masses and rare spellings."""
        answer = text[: text.index(0)] if 0 in text else text
        rare = {
            x
            for x in answer
            if self.letters[x] and self.counts[x + 1] - self.counts[x] < 4096
        }
        prefix = [0] * 5
        unordered = 0
        for width in range(2, len(answer) + 1):
            piece = answer[:width]
            if not any(self.letters[x] for x in piece):
                continue
            if set(piece) <= self.tokens[0]:
                unordered = width
            for i, source in enumerate(self.sources):
                if answer[0] not in self.tokens[i]:
                    continue
                if any(
                    source.words[q] == answer[0]
                    and tuple(source.words[q : q + width]) == piece
                    for q in range(source.first, source.stop - width + 1)
                ):
                    prefix[i] = width
        initial = [
            int(bool(self.letters[text[0]]) and text[0] in self.tokens[i])
            for i in (0, 4)
        ]
        favored = [int(bool(rare & self.tokens[i])) for i in (0, 1, 2, 4)]
        return (
            *prefix,
            *initial,
            unordered,
            *favored,
            int(bool(rare)),
            prefix[0],
            prefix[2],
            favored[0],
            favored[2],
        )

    def expected(
        self, train: memoryview[int], sites: Words, r: Reply
    ) -> dict[int, Words]:
        """Keep every equally supported witness and repeat the column choice."""
        support = Counter(train[p + 1] for p in sites)
        by_site = {p: self.evidence(tail(train, p)) for p in sites}
        expected: dict[int, Words] = {}
        for k in range(17):
            allowed = tuple(
                p for p in sites if k < 13 or support[train[p + 1]] == r.first_votes
            )
            strength = max(by_site[p][k] for p in allowed)
            voters = tuple(p for p in allowed if by_site[p][k] == strength)
            if len(voters) == len(allowed):
                continue
            origin = count(train, voters, r.width, 1).column
            x = train[origin + 1]
            expected[k] = (
                origin,
                len(voters),
                support[x],
                strength,
                int(r.column in voters),
                int(x in self.tokens[0]) + 2 * int(x in self.tokens[1]),
            )
        return expected


class ClueCheck:
    """Find matched proposals in training order using literal set membership."""

    def __init__(
        self, sources: tuple[Window, ...], flags: bytes, counts: memoryview[int]
    ) -> None:
        """Discard all positions outside the three observable articles or prefixes."""
        self.flags = flags
        self.counts = counts
        self.words = [
            set(s.words[s.first : s.stop]) - {0}
            for s in (sources[0], sources[1], sources[4])
        ]

    def match(self, x: int, y: int) -> bool:
        """Check the twofold upper bound in each direction separately."""
        f = self.counts[x + 1] - self.counts[x]
        g = self.counts[y + 1] - self.counts[y]
        return f <= 2 * g and g <= 2 * f

    def eligible(self, a: Words, b: Words, k: int) -> bool:
        """Require two pairs of different, alphabetic, similarly common Masses."""
        return (
            bool(self.flags[a[k]])
            and bool(self.flags[b[k]])
            and len({a[0], b[0], a[k], b[k]}) == 4
            and self.match(a[0], b[0])
            and self.match(a[k], b[k])
        )

    def expected(self, train: memoryview[int], panel: Words, r: Reply) -> list[Words]:
        """Keep the first shared pair and first distinction for E, P and U."""
        groups: dict[int, list[int]] = {}
        for p in panel:
            x = train[p + 1]
            if self.flags[x] and x not in self.words[0] and x not in self.words[1]:
                groups.setdefault(x, []).append(p)
        replies = {
            p: tail(train, p)
            for sites in groups.values()
            if len(sites) == r.first_votes
            for p in [count(train, tuple(sites), r.width, 1).column]
        }
        result: list[Words] = []
        todo = 15
        for k in range(1, 6):
            for u, v in combinations(replies, 2):
                a, b = replies[u], replies[v]
                if self.eligible(a, b, k):
                    seen = [
                        sum(1 << i for i, x in enumerate(a + b) if x in source)
                        for source in self.words
                    ]
                    methods = 1 + sum(
                        2 << j
                        for j, s in enumerate(self.words)
                        if (a[k] in s) != (b[k] in s)
                    )
                    if methods & todo:
                        result.append((u, v, *seen, k, methods & todo))
                        todo &= ~methods
                    if not todo:
                        return result
        return result


class Check:
    """Look up stored proposals and confirm each against the underlying text."""

    def __init__(self, base: Path, work: Path, split: str) -> None:
        """Open a single partition and the training text read-only."""
        prose = base / "prose"
        held = prose / split
        train = base / "links" / "index"
        self.starts = data(held / "starts")
        self.text = data(held / "text")
        self.pages = data(held / "pages")
        self.letters = (held / "letters").read_bytes()
        self.train = data(train / "text")
        self.boundary = data(train / "starts")
        self.articles = data(prose / "train" / "pages")
        self.local = data(work / f"{split}.local")
        self.permuted = data(work / f"{split}.permuted")
        self.sources = data(work / f"{split}.sources")
        self.one = data(prose / "literal" / f"{split}.one")
        self.pivots = data(work / f"{split}.pivots")
        self.slots = data(work / f"{split}.slots")
        self.filters = data(work / f"{split}.filters")
        self.mobility = data(work / f"{split}.mobility")
        self.counts = data(train / "counts")
        self.fallback = data(prose / "literal" / f"{split}.{FALLBACK}")
        self.changes = data(work / f"{split}.change")
        self.whole = data(prose / "literal" / f"{split}.{SIX_FALLBACK}")
        self.collections = data(work / f"{split}.sixchange")
        self.extra = {name: data(work / f"{split}.{name}") for name in extras.LABELS}
        self.revised = data(work / f"{split}.{extras.ELECTED}")
        self.ties = data(work / f"{split}.ties")
        self.roles = data(work / f"{split}.roles")
        self.clues = data(work / f"{split}.clues")
        self.witnesses = data(prose / "literal" / f"{split}.one.witnesses")
        self.cuts = len(self.text) - len(self.starts) - 1
        if (
            len(self.local) != 44 * self.cuts
            or len(self.one) != 8 * self.cuts
            or len(self.sources) != 2 * len(self.pages)
        ):
            raise ValueError("Wrong record count")

    @cached_property
    def longest(self) -> int:
        """Verify an exceptional length cap against the entire training stream."""
        maximum = current = 0
        for row, article in enumerate(self.articles):
            if row and article != self.articles[row - 1]:
                current = 0
            current += self.boundary[row + 1] - self.boundary[row] - 1
            maximum = max(maximum, current)
        return maximum

    def foreign(self, row: int, length: int) -> Window:
        """Verify equality of supplied token counts and natural boundaries."""
        source, size = self.sources[2 * row : 2 * row + 2]
        if size != length and size != min(length, self.longest):
            raise ValueError(("Different control size", row, size, length))
        if source and self.articles[source] == self.articles[source - 1]:
            raise ValueError("Control begins inside an article")
        first = self.boundary[source]
        stop = first
        i = source
        while size:
            if self.articles[i] != self.articles[source]:
                raise ValueError("Control spans articles")
            n = self.boundary[i + 1] - self.boundary[i] - 1
            stop += min(n, size) + int(size >= n)
            size -= min(size, n)
            i += 1
        return Window(self.train, self.boundary, first, stop)

    def reverse(self, origin: int) -> Words:
        """Retrieve only earlier training ballots, including the displaced control."""
        opening = tail(self.text, origin)
        best: Words = ()
        r = bisect_right(self.starts, origin) - 1
        for j in range(3, 6):
            if not opening[j - 1]:
                break
            i = 8 * (origin + j - r - 2)
            r0 = Reply._make(self.one[i : i + 8])
            if 2 <= r0.width < j and (not best or r0.width >= best[1]):
                best = (
                    r0.column,
                    r0.width,
                    j,
                    r0.sites,
                    r0.first_votes,
                    self.one[i - 3],
                )
        return best

    def windows(self, n: int) -> tuple[Window, ...]:
        """Recover the five eligible histories for a cut."""
        pos = n + 2
        # Each paragraph has one End, absent from the request numbers.
        lo, hi = 0, len(self.starts)
        while lo + 1 < hi:
            mid = (lo + hi) // 2
            if self.starts[mid] - mid <= pos:
                lo = mid
            else:
                hi = mid
        r = lo
        p, start = pos + r, self.starts[r]
        first = bisect_left(self.pages, self.pages[r])
        article = self.starts[first]
        prior = Window(self.text, self.starts, article, start)
        same = Window(self.text, self.starts, start, p + 1)
        joint = Window(self.text, self.starts, article, p + 1)
        shuffle = Window(self.permuted, self.starts, article, start)
        foreign = self.foreign(r, start - article - (r - first))
        return prior, same, joint, shuffle, foreign

    def verify(self, n: int, offset: int) -> None:
        """Check a specified physical cut and its later exposure identities."""
        sources = self.windows(n)
        prior, same, joint = sources[:3]
        p = same.stop - 1
        cue = tuple(self.text[same.first : same.stop])
        answers = [s.full(cue) for s in sources]
        local = [x for a in answers for x in a]
        within = same.short(cue)
        local.extend(within)
        width, witness = joint.short(cue)
        if answers[0].width > within[0]:
            # No partial-row witness participates. The full ballot's
            # final survivor must supply the identical first Mass.
            if self.text[witness + 1] != self.text[answers[0].column + 1]:
                raise ValueError(("Earlier first ballot mismatch", n))
            witness = answers[0].column
        local.extend((width, witness))
        if tuple(local) != tuple(self.local[n * 44 : (n + 1) * 44]):
            raise ValueError(("Local ballot mismatch", n, local))
        if p + 6 < self.starts[bisect_right(self.starts, p)] - 1:
            target = self.text[p + 1 : p + 7]
            for i, s in enumerate((prior, same)):
                present = any(
                    self.text[q : q + 6] == target for q in range(s.first, s.stop - 5)
                )
                if present != (self.local[(n + 6) * 44 + 8 * i] >= 6):
                    raise ValueError(("Prior presence mismatch", n, i))
        self.verify_live(n, prior, cue, answers[2], whole=False)
        self.verify_live(n, prior, cue, answers[2], whole=True)
        self.verify_pivots(n, sources, answers)
        self.verify_slots(n, sources, cue)
        self.verify_filters(n, sources, offset)
        self.verify_extra(n, prior, cue, offset)
        self.verify_ties(n, sources, offset)
        self.verify_roles(n, sources, offset)
        self.verify_clues(n, sources, offset)

    def verify_clues(self, n: int, sources: tuple[Window, ...], offset: int) -> None:
        """Recount first-word support and both witness choices independently."""
        r = Reply._make(self.one[n * 8 : n * 8 + 8])
        expected: list[Words] = []
        if r.compact and r.sites > 1:
            sites = tuple(self.witnesses[offset : offset + r.sites])
            support = Counter(self.train[p + 1] for p in sites)
            if sum(v == r.first_votes for v in support.values()) >= 2:
                expected = ClueCheck(sources, self.letters, self.counts).expected(
                    self.train, sites, r
                )
        numbers = self.clues[::5]
        observed: list[Words] = []
        for i in range(bisect_left(numbers, n), bisect_right(numbers, n)):
            u, v, b, c = self.clues[i * 5 + 1 : i * 5 + 5]
            observed.append(
                (u, v, b & 65535, b >> 16, c & 65535, (c >> 16) & 255, c >> 24)
            )
        if observed != expected:
            raise ValueError(("Later clues disagree", n, expected, observed))

    def elected(self, n: int, reply: Words) -> Words:
        """Return the independently verified full column vote."""
        complete = self.extra["J-full"]
        j = bisect_left(complete[::7], n) * 7
        if j < len(complete) and complete[j] == n:
            return tuple(complete[j + 1 : j + 7])
        return reply

    def verify_roles(self, n: int, sources: tuple[Window, ...], offset: int) -> None:
        """Review all frame variants on the original and elected ballot."""
        r = Reply._make(self.one[n * 8 : n * 8 + 8])
        expected: dict[int, Words] = {}
        if r.compact and r.sites > 1:
            panel = [
                tail(self.train, p) for p in self.witnesses[offset : offset + r.sites]
            ]
            reply = tail(self.train, r.column)
            elected = self.elected(n, reply)
            marks = variations(panel, reply, self.letters)
            fresh = variations(panel, elected, self.letters)
            cue = tuple(self.text[sources[1].first : sources[1].stop])
            for rule in range(13):
                use = fresh if rule == 12 else marks
                allowed = use.get(rule, use[0])
                if not allowed:
                    continue
                which = {1: 0, 2: 1, 3: 3, 4: 4}.get(rule, 2)
                query = cue + (elected if rule == 12 else reply)
                found = GapCheck(sources[which], query, self.letters).placement(
                    rule, allowed
                )
                if found:
                    expected[rule] = (*found, int(use[0] != use[11]))
        numbers = self.roles[::7]
        observed = {
            self.roles[7 * i + 1]: tuple(self.roles[7 * i + 2 : 7 * i + 7])
            for i in range(bisect_left(numbers, n), bisect_right(numbers, n))
        }
        if observed != expected:
            raise ValueError(("Role placements differ", n, expected, observed))

    def verify_ties(self, n: int, sources: tuple[Window, ...], offset: int) -> None:
        """Re-elect each disputed column by direct searches of complete strings."""
        r = Reply._make(self.one[n * 8 : n * 8 + 8])
        expected: dict[int, int] = {}
        if r.compact and r.sites > 1:
            sites = tuple(self.witnesses[offset : offset + r.sites])
            panel = [tail(self.train, p) for p in sites]
            visible = {
                name: tuple(s.words[s.first : s.stop])
                for name, s in zip("EPJSU", sources, strict=True)
                if name != "J"
            }
            ballot = Columns(visible["P"], visible, self.letters, self.counts)
            for bit, name in enumerate(METHODS):
                p = sites[ballot.decide(name, panel)]
                if p != r.column:
                    expected[p] = expected.get(p, 0) | (1 << bit)
        numbers = self.ties[::4]
        # The protected and unprotected End ballots can emit the same
        # witness in two records. Their method bits must be disjoint.
        observed: dict[int, int] = {}
        mask = 0
        for i in range(bisect_left(numbers, n), bisect_right(numbers, n)):
            p, low, high = self.ties[i * 4 + 1 : i * 4 + 4]
            methods = low | (high << 32)
            if mask & methods:
                raise ValueError(("Repeated column decision", n, p))
            mask |= methods
            observed[p] = observed.get(p, 0) | methods
        if observed != expected:
            raise ValueError(("Column choices differ", n, expected, observed))

    def verify_extra(self, n: int, earlier: Window, cue: Words, offset: int) -> None:
        """Reconstruct all experimental live decisions independently."""
        first = bisect_left(self.starts, earlier.first)
        stop = bisect_left(self.starts, earlier.stop)
        rows = [
            self.text[self.starts[i] : self.starts[i + 1] - 1]
            for i in range(first, stop)
        ]
        r = Reply._make(self.one[n * 8 : n * 8 + 8])
        sites = self.witnesses[offset : offset + r.sites] if r.compact else ()
        expected = extras.live(
            cue, rows, r.column, sites, self.train, self.letters, self.counts
        )
        observed = {}
        for name, changed in self.extra.items():
            i = bisect_left(changed[::7], n) * 7
            if i < len(changed) and changed[i] == n:
                observed[name] = tuple(changed[i + 1 : i + 7])
        if observed != expected:
            raise ValueError(("Experimental choices differ", n, expected, observed))
        revision = extras.elected(
            cue, rows, r.column, sites, self.train, self.letters, self.counts
        )
        i = bisect_left(self.revised[::7], n) * 7
        actual = (
            tuple(self.revised[i + 1 : i + 7])
            if i < len(self.revised) and self.revised[i] == n
            else ()
        )
        if revision != actual:
            raise ValueError(("Elected placement differs", n, revision, actual))

    def verify_live(
        self, n: int, earlier: Window, cue: Words, joint: Reply, *, whole: bool
    ) -> None:
        """Compare the separate Python writer with the published exchange ledger."""
        ballot = Reply._make(
            (self.whole if whole else self.fallback)[n * 8 : n * 8 + 8]
        )
        selected = ballot.whole if whole else ballot.column
        original = tail(self.train, selected) if selected else ()
        first = bisect_left(self.starts, earlier.first)
        stop = bisect_left(self.starts, earlier.stop)
        rows = [
            self.text[self.starts[i] : self.starts[i + 1] - 1]
            for i in range(first, stop)
        ]
        result = complete(cue, rows, ballot.width, original, whole=whole)
        if result.paragraph is not None and (
            result.position is None
            or self.starts[first + result.paragraph] + result.position
            != (joint.whole if whole else joint.column)
            or result.width != joint.width
            or result.witnesses != joint.sites
        ):
            raise ValueError(("Live origin mismatch", n, result, joint))
        changes = self.collections if whole else self.changes
        i = bisect_left(changes[::7], n) * 7
        changed = i < len(changes) and changes[i] == n
        recorded = tuple(changes[i + 1 : i + 7]) if changed else original
        if result.reply != recorded or changed != (result.reply != original):
            raise ValueError(("Live reply mismatch", n, result, recorded))

    def variation(self, sites: Words, p: int) -> int:
        """Compare all possible alphabetic replacements in the training rows."""
        answer = tail(self.train, p)
        bits = 0
        for q in sites:
            if q == p:
                continue
            proposal = tail(self.train, q)
            for i in range(5):
                if (
                    not answer[i + 1]
                    or not self.letters[answer[i]]
                    or not self.letters[proposal[i]]
                ):
                    continue
                if proposal[i] == answer[i]:
                    bits |= 1 << (i + 15)
                    continue
                bits |= 1 << i
                if (not i or proposal[i - 1] == answer[i - 1]) and proposal[
                    i + 1
                ] == answer[i + 1]:
                    bits |= 1 << (i + 5)
                if answer[:i] == proposal[:i] and answer[i + 1 :] == proposal[i + 1 :]:
                    bits |= 1 << (i + 10)
        return bits

    def verify_filters(self, n: int, sources: tuple[Window, ...], offset: int) -> None:
        """Check each restricted witness set against the original compact ledger."""
        r = Reply._make(self.one[n * 8 : n * 8 + 8])
        expected: dict[int, Words] = {}
        bits = 0
        if r.compact and r.sites > 1:
            sites = tuple(self.witnesses[offset : offset + r.sites])
            bits = self.variation(sites, r.column)
            expected = Links(sources, self.counts, self.letters).expected(
                self.train, sites, r
            )
        if self.mobility[n] != bits:
            raise ValueError(("Training variation mismatch", n, bits))
        records = self.filters[::4]
        observed: dict[int, Words] = {}
        for i in range(bisect_left(records, n), bisect_right(records, n)):
            origin, counts, flags = self.filters[i * 4 + 1 : i * 4 + 4]
            observed[flags & 255] = (
                origin,
                counts & 65535,
                counts >> 16,
                flags >> 8 & 255,
                flags >> 16 & 255,
                flags >> 24,
            )
        if expected != observed:
            raise ValueError(("Restriction mismatch", n, expected, observed))

    def verify_slots(self, n: int, sources: tuple[Window, ...], cue: Words) -> None:
        """Replay each possible replacement and both one-sided voters."""
        proposal = cue + tail(self.train, self.one[n * 8 + 5])
        expected = [GapCheck(s, proposal, self.letters).ballot() for s in sources]
        records = self.slots[::11]
        observed = {
            self.slots[i * 11 + 1]: tuple(self.slots[i * 11 + 2 : i * 11 + 11])
            for i in range(bisect_left(records, n), bisect_right(records, n))
        }
        if observed != {k: x for k, x in enumerate(expected) if x}:
            raise ValueError(("Slot mismatch", n, expected, observed))

    def verify_pivots(
        self, n: int, sources: tuple[Window, ...], answers: list[Reply]
    ) -> None:
        """Check all eight directions at a cut, including absent witnesses."""
        initial = tail(self.train, self.one[n * 8 + 5])
        expected = [s.second(initial) for s in sources]
        expected.extend(self.reverse(a.column) for a in answers[:3])
        records = self.pivots[::8]
        observed = {
            self.pivots[i * 8 + 1]: tuple(self.pivots[i * 8 + 2 : i * 8 + 8])
            for i in range(bisect_left(records, n), bisect_right(records, n))
        }
        if observed != {k: x for k, x in enumerate(expected) if x}:
            raise ValueError(("Pivot mismatch", n, expected, observed))

    def run(self, stride: int) -> None:
        """Check sampled ballots and the inventory of every shuffled paragraph."""
        if stride < 1:
            raise ValueError("Use a positive stride")
        for r in range(len(self.pages)):
            start, stop = self.starts[r], self.starts[r + 1]
            a = self.text[start:stop]
            b = self.permuted[start:stop]
            if Counter(a) != Counter(b) or any(
                x != y and not self.letters[x] for x, y in zip(a, b, strict=True)
            ):
                raise ValueError(("Permutation mismatch", r))
        offset = 0
        for n in range(self.cuts):
            if n % stride == 0:
                self.verify(n, offset)
            if self.one[8 * n] >= 3 and self.one[8 * n + 1] <= 256:
                offset += self.one[8 * n + 1]
        if offset != len(self.witnesses):
            raise ValueError("Unexpected compact witness length")
        print(
            "paragraphs",
            len(self.pages),
            "ballots",
            len(range(0, self.cuts, stride)),
            "stride",
            stride,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--stride", type=int)
    args = parser.parse_args()
    check = Check(home(pilot=args.pilot), workspace(pilot=args.pilot), args.split)
    check.run(args.stride or (1 if args.pilot else 4093))
