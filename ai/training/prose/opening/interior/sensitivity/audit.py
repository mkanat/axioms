"""Directly replace a spelling, rerun the earlier comparisons, and replay live."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.opening.audit import expected
from ai.training.prose.opening.interior.sensitivity.ledger import ARMS, cases
from ai.training.prose.opening.interior.sensitivity.run import paths
from ai.training.prose.opening.ledger import CODE, FRAME, Matrix, Text, mapped, numbers
from ai.training.prose.opening.run import compile_cpp
from ai.training.recurrence.interior.audit import common, compare, overlap, weight

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.opening.interior.sensitivity.ledger import Case
    from ai.training.prose.opening.interior.sensitivity.run import Paths
    from ai.training.prose.opening.ledger import Tokens

FRESH = (1 << 30) - 1


class Donor(NamedTuple):
    """One ranking site and the label of its symbolic vote."""

    site: int
    label: int
    inside: Tokens
    distance: int


class Scores(NamedTuple):
    """Keep the two end scores separate throughout the direct calculation."""

    amount: int
    best: int
    left: int
    right: int
    backwards: int
    rev_left: int
    rev_right: int

    def keys(self, distance: int) -> tuple[Tokens, ...]:
        """Compare the rank used by each of the four earlier rules."""
        x, y = sorted((self.left, self.right), reverse=True)
        u, v = sorted((self.rev_left, self.rev_right), reverse=True)
        return (
            (self.best, x, y),
            (self.amount,),
            (self.backwards, u, v),
            (self.amount, -distance),
        )


def score(x: Tokens, y: Tokens) -> Scores:
    """Compute fresh overlays at every displacement of the two intervals."""
    return Scores(
        overlap(x, y),
        compare(x, y)[0],
        weight(x, y),
        weight(x[::-1], y[::-1]),
        compare(x, y[::-1])[0],
        weight(x, y[::-1]),
        weight(x[::-1], y),
    )


def changes(before: Scores, after: Scores) -> int:
    """Recover which counts decreased by direct subtraction."""
    delta = 0
    for i, (a, b) in enumerate(zip(before, after, strict=True), 1):
        if a - b not in {0, 1}:
            raise ValueError("Unexpected signed displacement change")
        delta |= (a - b) << i
    return delta


class Votes(NamedTuple):
    """Local symbolic labels and first contributing physical positions."""

    choices: Tokens
    origins: Tokens


def choose(donors: list[Donor], scores: dict[int, Scores]) -> Votes:
    """Filter all sites, count surviving symbolic votes and take the earliest."""
    keys = [scores[d.site].keys(d.distance) for d in donors]
    choices: list[int] = []
    origins: list[int] = []
    for values in zip(*keys, strict=True):
        best = max(values)
        keep = [d for d, k in zip(donors, values, strict=True) if k == best]
        label = Counter(d.label for d in keep).most_common(1)[0][0]
        choices.append(label)
        origins.append(next(d.site for d in keep if d.label == label))
    return Votes(tuple(choices), tuple(origins))


def replaced(x: Tokens, i: int) -> Tokens:
    """Leave every position except the chosen occurrence unchanged."""
    if FRESH in x or not 0 <= i < len(x):
        raise ValueError("Not a fresh single occurrence")
    return (*x[:i], FRESH, *x[i + 1 :])


class Replay:
    """Cross-check evidence against the shared training tables."""

    def __init__(self, p: Paths, split: str) -> None:
        """Only prefix positions are used here."""
        self.p = p
        index = p.source / "links" / "index"
        self.matrix = Matrix(p.opening)
        self.train = Text(index)
        self.target = Text(p.source / "prose" / split)
        self.counts = numbers(index / "counts")
        self.alpha = mapped(p.opening / f"{split}.letters")
        self.one = numbers(p.source / "prose" / "literal" / f"{split}.one")
        if len(self.alpha) > FRESH or len(self.counts) > FRESH + 1:
            raise ValueError("The reserved ID may no longer be fresh")
        self.live_inputs: list[str] = []
        self.live_answers: list[Tokens] = []

    def literal(
        self, c: Case, prompts: list[Tokens], positions: memoryview[int]
    ) -> int:
        """Enumerate the matching last triples and test maximum width from scratch."""
        text, p = self.train.text, prompts[0]
        i = 8 * c.track.number
        w, count, _, first = self.one[i : i + 4]
        if w < 3 or w > c.ballot.z or any(p[-w:] != x[-w:] for x in prompts):
            raise ValueError("The longest literal was touched")
        lo, hi = self.counts[p[-1] : p[-1] + 2]
        key = (p[-2], p[-3])

        def pair(at: int) -> tuple[int, int]:
            return text[at - 1], text[at - 2] if text[at - 1] else 0

        left = bisect_left(positions, key, lo, hi, key=pair)
        right = bisect_right(positions, key, left, hi, key=pair)
        found = 0
        previous = {x[-w - 1] for x in prompts}
        for at in positions[left:right]:
            if w > 3 and tuple(text[at - w + 1 : at - 2]) != p[-w:-3]:
                continue
            if text[at - w] in previous:
                raise ValueError("A longer literal exists")
            found += 1
        if found != count or tuple(text[first + 1 - w : first + 1]) != p[-w:]:
            raise ValueError("Different literal support")
        return w

    def fixed(self, c: Case, prompts: list[Tokens], w: int) -> None:
        """Reconsider even the earlier rejected sites of the selected frame."""
        d, b = c.decision, c.ballot
        start, n = FRAME.unpack_from(self.matrix.frames, d.frame * FRAME.size)[-2:]
        views = [x[d.width :] for x in prompts]
        total = 0
        current: list[list[int]] = [[] for _ in views]
        a = d.left
        z = max(d.right, w)
        for i in range(start, start + n):
            site = self.matrix.site(i)
            if site.tier or site.cut - site.width < d.left + d.right:
                continue
            y = tuple(self.train.row(site.row, site.cut)[site.width :])
            if (
                y[: d.left] != views[0][: d.left]
                or y[-d.right :] != views[0][-d.right :]
            ):
                continue
            total += 1
            size = min(len(y), len(views[0]))
            for kept, x in zip(current, views, strict=True):
                u = min(common(x, y), size - d.right)
                v = min(common(x[::-1], y[::-1]), size - d.left)
                length = min(size, u + v)
                if min(u - d.left, v - d.right) < 0 or x == y or length > d.length:
                    raise ValueError("Exposure altered eligibility or improved a rival")
                if length == d.length:
                    kept.append(i)
                    a, z = max(a, u), max(z, v)
        if (
            total != d.original.sites
            or (a, z) != (b.a, b.z)
            or any(tuple(k) != tuple(c.sites) for k in current)
        ):
            raise ValueError("The earlier pool, trim or retained sites changed")

    def prepare(self, c: Case, p: Tokens) -> list[Donor]:
        """Group by symbolic proposals independently, including the nonleaders."""
        b, t = c.ballot, c.track
        symbols = tuple(range(-1, -1 - b.width, -1))
        labels: dict[Tokens, list[int]] = defaultdict(list)
        ordered: list[Tokens] = []
        for index in c.sites:
            site = self.matrix.site(index)
            key = site.answer(self.train, symbols, b.width)
            labels[key].append(index)
            ordered.append(key)
        top = max(map(len, labels.values()))
        groups = sorted(labels, key=lambda x: len(labels[x]) != top)
        rank = {v: i for i, v in enumerate(groups)}
        leaders = sum(len(v) == top for v in labels.values())
        if (len(groups), leaders, top) != (t.proposals, t.leaders, b.top):
            raise ValueError("Wrong symbolic groups")
        for i, key in enumerate(groups):
            site = self.matrix.site(labels[key][0])
            words = site.answer(self.train, p, b.width)
            if words + (0,) * (6 - len(words)) != t.candidate(i):
                raise ValueError("A transferred proposal changed")
        result: list[Donor] = []
        for index, name in zip(c.sites, ordered, strict=True):
            if rank[name] >= leaders:
                continue
            y = self.matrix.site(index)
            donor = tuple(self.train.row(y.row, y.cut)[y.width :])
            result.append(
                Donor(
                    index,
                    rank[name],
                    donor[b.a : -b.z],
                    abs(b.cut - b.width - len(donor)),
                )
            )
        return result

    def check(self, c: Case, at: list[int], positions: memoryview[int]) -> None:
        """Alter exactly one spelling per replay and require the same prior choices."""
        d = c.decision
        p = tuple(self.target.row(d.row, d.cut))
        prompts = [p, *(replaced(p, i) for i in at)]
        w = self.literal(c, prompts, positions)
        self.fixed(c, prompts, w)
        earlier = expected(d, w, self.matrix, self.train, p)
        flags = "".join(str(self.alpha[i]) for i in p[:5])
        for x in prompts:
            self.live_inputs.append(" ".join(map(str, (w, len(x), flags, *x))))
            self.live_answers.append(earlier)
        self.votes(c, at, prompts)

    def votes(self, c: Case, at: list[int], prompts: list[Tokens]) -> None:
        """Directly re-rank unedited and edited intervals on the fixed witnesses."""
        d, b, t = c.decision, c.ballot, c.track
        p = prompts[0]
        donors = self.prepare(c, p)
        start = b.width + b.a
        x = p[start : -b.z]
        original = {y.site: score(x, y.inside) for y in donors}
        chosen = choose(donors, original)
        if chosen != (t.original, tuple(b.sites[i] for i in ARMS)):
            raise ValueError("Unexpected unaltered vote")
        for i, edited in zip(at, prompts[1:], strict=True):
            results = {y.site: score(edited[start : -b.z], y.inside) for y in donors}
            after = choose(donors, results)
            code = self.flags(x, p[i], d.cut - i - 1)
            for y in donors:
                delta = changes(original[y.site], results[y.site])
                code |= delta | int(p[i] in y.inside)
                if y.site == chosen.origins[0] and delta & 4:
                    code |= 256
            if t.edit(i) != (code, after.choices):
                raise ValueError((d.number, i, "Unexpected post-intervention vote"))

    def flags(self, x: Tokens, word: int, left: int) -> int:
        """Reconstruct spelling and distance labels without the held-out ending."""
        f = 512 * self.alpha[word]
        if f and (
            word + 1 >= len(self.counts)
            or self.counts[word + 1] - self.counts[word] < 100000
        ):
            f |= 1024
        return f | (2048 * int(left >= 12)) | (4096 * int(x.count(word) > 1))

    def live(self) -> None:
        """Rerun the complete opening selection using just the original and edited words."""
        with tempfile.TemporaryDirectory(dir=self.p.output) as folder:
            exe = compile_cpp(CODE / "live.cpp", Path(folder))
            result = subprocess.check_output(
                [exe, self.p.source, self.p.opening],
                input="\n".join(self.live_inputs) + "\n",
                text=True,
            )
        for row, wanted in zip(result.splitlines(), self.live_answers, strict=True):
            if tuple(map(int, row.split())) != wanted:
                raise ValueError("Unexpected live change in an earlier decision")
        print(
            len(self.live_answers),
            "live inputs matched including earlier votes and training origins",
        )


def selected(c: Case) -> Iterator[int]:
    """Sample one unrestricted position and one isolated change, if present."""
    t = c.track
    if not t.n:
        return
    yield t.start + t.number % t.n
    start = t.candidate(t.original[0])
    for i in range(t.start, t.start + t.n):
        f, labels = t.edit(i)
        if f & 254 == 4 and t.candidate(labels[0]) != start:
            yield i
            return


def exceptions(path: Path) -> dict[int, set[int]]:
    """Add every shift-only intervention changing an exact six-token outcome."""
    result: dict[int, set[int]] = defaultdict(set)
    with path.open(encoding="ascii") as f:
        next(f)
        for line in f:
            n, _, _, i, _, _, _, gain, loss = map(int, line.split())
            if gain or loss:
                result[n].add(i)
    return result


def audit(split: str, kind: str) -> None:
    """Check regular samples and the scoring pass's rare exact changes."""
    p = paths(kind)
    replay = Replay(p, split)
    posts = numbers(p.source / "links" / "index" / "positions")
    added = exceptions(p.output / f"{split}.changes") if kind == "full" else {}
    total = checked = edits = earlier = 0
    for j, c in enumerate(cases(p, split)):
        total += 1
        extra = added.pop(c.track.number, set())
        earlier += len(extra)
        if j % 997 and not extra:
            continue
        extra.update(selected(c))
        replay.check(c, sorted(extra), posts)
        checked += 1
        edits += len(extra)
    if added:
        raise ValueError("Some rare interventions were skipped")
    print(
        kind,
        split,
        checked,
        "of",
        total,
        "originals and",
        edits,
        "edits",
        *(
            ("including", earlier, "exact changes")
            if kind == "full"
            else ("without scoring",)
        ),
    )
    replay.live()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--sample", choices=("full", "earlier"), default="full")
    args = parser.parse_args()
    if args.sample == "earlier" and args.split != "dev":
        parser.error("The earlier audit is for development only")
    audit(args.split, args.sample)
