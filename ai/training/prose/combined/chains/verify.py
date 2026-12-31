"""Independently check named runs, exposure, and both stopping positions from raw files."""

from __future__ import annotations

from array import array
from bisect import bisect_left, bisect_right
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.prose.combined.chains.adaptive import choose
from ai.training.prose.combined.chains.run import parse, records

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.combined.chains.run import Case
    from ai.training.prose.live.names import Words


def numbers(path: Path) -> memoryview[int]:
    """Read little-endian four-byte fields, allowing a completely empty overlay."""
    return memoryview(mapped(path) if path.stat().st_size else b"").cast("I")


class Start(NamedTuple):
    """Address a single original opening."""

    n: int
    row: int
    visible: int


class References:
    """Keep paragraph and article boundaries separate from all writing decisions."""

    def __init__(self, case: Case) -> None:
        """Count request numbers by paragraph. Boundaries do not get their own turn."""
        self.text = numbers(case.text / "text")
        self.starts = numbers(case.text / "starts")
        self.pages = numbers(case.text / "pages")
        self.cuts = array("I", (p - i - 2 for i, p in enumerate(self.starts)))

    def locate(self, n: int) -> Start:
        """Recover the exact length offered at the start."""
        row = bisect_right(self.cuts, n) - 1
        return Start(n, row, n - self.cuts[row] + 1)

    def prefix(self, start: Start) -> Words:
        """Only this part of the current paragraph is visible."""
        a = self.starts[start.row]
        return tuple(self.text[a : a + start.visible])

    def earlier(self, start: Start) -> tuple[Words, ...]:
        """Earlier paragraphs are visible in full."""
        row = start.row
        first = bisect_left(self.pages, self.pages[row])
        return tuple(
            tuple(self.text[self.starts[i] : self.starts[i + 1] - 1])
            for i in range(first, row)
        )

    def future(self, start: Start) -> Words:
        """For scoring only, including End."""
        begin, stop = self.starts[start.row : start.row + 2]
        return tuple(self.text[begin + start.visible : stop])


class Presence:
    """Check T directly from posting lists, without using the width or exposure files."""

    def __init__(self, case: Case) -> None:
        """Only training positions enter a lookup."""
        self.text = numbers(case.training / "text")
        self.counts = numbers(case.training / "counts")
        self.positions = numbers(case.training / "positions")
        self.stride = len(self.counts) - 1

    def _previous(self, position: int) -> int:
        word = self.text[position - 1]
        return self.stride * word + self.text[position - 2] if word else 0

    def _sites(self, piece: Words) -> memoryview[int]:
        """Find the one-, two- or three-position piece ending at each site."""
        a, b = self.counts[piece[-1] : piece[-1] + 2]
        if len(piece) > 1:
            key = piece[-2] * self.stride
            if len(piece) > 2:
                key += piece[-3]
            stop = key + (1 if len(piece) > 2 else self.stride)
            a = bisect_left(self.positions, key, a, b, key=self._previous)
            b = bisect_left(self.positions, stop, a, b, key=self._previous)
        return self.positions[a:b]

    def contains(self, words: Words) -> bool:
        """Test equality at a shortest list of triple witnesses."""
        if not words or max(words) >= self.stride:
            return False
        if len(words) <= 3:
            return bool(self._sites(words))
        sites, offset = min(
            ((self._sites(words[i - 2 : i + 1]), i) for i in range(2, len(words))),
            key=lambda pair: len(pair[0]),
        )
        return any(
            tuple(self.text[p - offset : p - offset + len(words)]) == words
            for p in sites
            if p >= offset
        )

    def confirm(self, words: Words, t: int) -> None:
        """Verify availability of the claimed length and absence at the next length."""
        if t > len(words) or (t and not self.contains(words[:t])):
            raise ValueError("Missing training sequence")
        if t < len(words) and self.contains(words[: t + 1]):
            raise ValueError("Longer training sequence found")


def longest(words: Words, visible: tuple[Words, ...]) -> int:
    """Compare with every earlier occurrence ending inside the supplied region."""
    best = 0
    if not words:
        return best
    for row in visible:
        for j, w in enumerate(row):
            if w == words[0]:
                h = 1
                while j + h < len(row) and h < len(words) and words[h] == row[j + h]:
                    h += 1
                best = max(best, h)
    return best


class Outcome(NamedTuple):
    """Consecutive ordinary matches and first decisive event."""

    real: int
    reason: int

    def encode(self) -> str:
        """Print the two integer fields separated by a dot."""
        return f"{self.real}.{self.reason}"


class Replay:
    """Read the two original training positions directly, without a Prior file."""

    def __init__(self, case: Case) -> None:
        """Index each overlay by request number without expanding the stream."""
        self.ref = References(case)
        self.available = Presence(case)
        self.origins = numbers(case.table("literal", "one"))
        self.change: dict[tuple[str, str], memoryview[int]] = {}
        for voice, task in (("whole", "six"), ("column", "next")):
            strong = "short_" if case.pilot else "strong_"
            history = "sixchange" if voice == "whole" else "change"
            self.change[("strong", voice)] = numbers(
                case.table("literal", strong + task)
            )
            self.change[("history", voice)] = numbers(case.table("history", history))
            self.change[("combined", voice)] = numbers(case.table("combined", task))
            if case.extra:
                self.change[("corroborate", voice)] = numbers(
                    case.extra.with_name(case.extra.name + "." + task)
                )

    def original(self, n: int, voice: str) -> Words:
        """Read from the chosen training site, stopping at the first End."""
        p = self.origins[8 * n + (3 if voice == "whole" else 5)]
        if not p:
            return ()
        answer = tuple(self.available.text[p + 1 : p + 7])
        return answer[: answer.index(0) + 1] if 0 in answer else answer

    def answer(self, start: Start, writer: str, voice: str) -> Words:
        """Expand one sparse reply on request."""
        if writer == "one":
            return self.original(start.n, voice)
        changes = self.change[("history" if writer == "guarded" else writer, voice)]
        offset = 7 * bisect_left(changes[::7], start.n)
        if offset == len(changes) or changes[offset] != start.n:
            return self.original(start.n, voice)
        piece = tuple(changes[offset + 1 : offset + 7])
        if piece[0] == 2**32 - 1:
            return ()
        if writer == "guarded" and piece == self.ref.prefix(start)[-6:]:
            return self.original(start.n, voice)
        return piece[: piece.index(0) + 1] if 0 in piece else piece

    def score(self, start: Start, route: str, reference: Words) -> Outcome:
        """Relaunch after every successful stride until a terminal observation."""
        writer, voice, k = route.split("_")
        stride = int(k)
        total = 0
        while total < len(reference):
            here = Start(start.n + total, start.row, start.visible + total)
            reply = self.answer(here, writer, voice)
            if not reply:
                return Outcome(total, 3)
            for w in reply[:stride]:
                truth = reference[total]
                if truth != w:
                    return Outcome(total, 1 if not w else 2 if not truth else 0)
                if w == 0:
                    return Outcome(total, 4)
                total += 1
        raise ValueError("Missing End marker")

    def verify(self, row: dict[str, str]) -> None:
        """Compare all independently recovered outcomes and availability lengths."""
        start = self.ref.locate(int(row["number"]))
        if (self.ref.pages[start.row], start.row, start.visible) != tuple(
            int(row[k]) for k in ("page", "row", "visible")
        ):
            raise ValueError(f"Wrong opening {start}")
        real = self.ref.future(start)
        self.available.confirm(real[:-1], int(row["training"]))
        e = longest(real[:-1], self.ref.earlier(start))
        p = longest(real[:-1], (self.ref.prefix(start),))
        if (e, p) != (int(row["earlier"]), int(row["prefix"])):
            raise ValueError(f"Wrong article availability at {start}")
        for key, result in row.items():
            if key.endswith(("_1", "_6")):
                found = self.score(start, key, real).encode()
                if found != result:
                    raise ValueError(
                        f"At {start} for {key} obtained {found}, expected {result}"
                    )

    def widths(self, start: Start, training: int, article: int) -> None:
        """Confirm T in postings and J by full scans of reversed visible paragraphs."""
        prefix = self.ref.prefix(start)
        if training > len(prefix) or (
            training and not self.available.contains(prefix[-training:])
        ):
            raise ValueError("Missing initial training alignment")
        if training < len(prefix) and self.available.contains(prefix[-training - 1 :]):
            raise ValueError("Longer initial training alignment")
        rows = tuple(row[::-1] for row in self.ref.earlier(start))
        if article != longest(prefix[::-1], (*rows, prefix[:-6][::-1])):
            raise ValueError(f"Wrong initial article width at {start}")

    def adaptive(self, start: Start, route: str, reference: Words) -> Outcome:
        """Resolve the next action again from the two sparse offers."""
        method, policy = route.split("_", 1)
        total = 0
        pending: Words = ()
        while total < len(reference):
            current = Start(start.n + total, start.row, start.visible + total)
            w = self.answer(current, method, "whole")
            c = self.answer(current, method, "column")
            take, pending = choose(policy, w, c, pending, first=total == 0)
            if not take:
                return Outcome(total, 3)
            for x in take:
                y = reference[total]
                if x != y:
                    return Outcome(total, 1 if not x else 2 if not y else 0)
                if not y:
                    return Outcome(total, 4)
                total += 1
        raise ValueError("Unterminated reference")

    def opportunities(
        self, start: Start, method: str, reference: Words
    ) -> dict[str, str]:
        """Enumerate viable prefixes forward, counting every reached opening once."""
        choices: dict[int, tuple[Words, Words]] = {}

        def search(lengths: tuple[int, ...]) -> Outcome:
            agenda = [0]
            visited = {0}
            best = 0
            while agenda:
                moved = agenda.pop()
                if moved not in choices:
                    p = Start(start.n + moved, start.row, start.visible + moved)
                    choices[moved] = (
                        self.answer(p, method, "whole"),
                        self.answer(p, method, "column"),
                    )
                for answer in choices[moved]:
                    for k, w in enumerate(answer[: lengths[-1]], 1):
                        landing = moved + k
                        if w != reference[landing - 1]:
                            break
                        if not w:
                            return Outcome(landing - 1, 1)
                        best = max(best, landing)
                        if k in lengths and landing not in visited:
                            visited.add(landing)
                            agenda.append(landing)
            return Outcome(best, 0)

        menus = {"one": (1,), "six": (6,), "mixed": (1, 6), "any": (1, 2, 3, 4, 5, 6)}
        return {
            f"{method}_{name}": search(strides).encode()
            for name, strides in menus.items()
        }


def verify(case: Case) -> None:
    """Use every pilot prefix and a fixed systematic sample at full scale."""
    replay = Replay(case)
    expected = (
        range(replay.ref.cuts[-1])
        if case.pilot
        else range(17, replay.ref.cuts[-1], 32771)
    )
    for row, n in zip(records(case.out / "sample.tsv"), expected, strict=True):
        if int(row["number"]) != n:
            raise ValueError("Incorrect systematic sample")
        replay.verify(row)
    for row, n in zip(records(case.out / "adaptive_sample.tsv"), expected, strict=True):
        start = replay.ref.locate(n)
        reference = replay.ref.future(start)
        if int(row.pop("number")) != n:
            raise ValueError("Incorrect decision sample")
        for key, outcome in row.items():
            if replay.adaptive(start, key, reference).encode() != outcome:
                raise ValueError(f"Adaptive score differs on {n} in {key}")
    for row, n in zip(records(case.out / "reach_sample.tsv"), expected, strict=True):
        start = replay.ref.locate(n)
        reference = replay.ref.future(start)
        values = {"number": str(n)}
        methods = ["history", "combined"]
        if case.extra:
            methods.append("corroborate")
        for method in methods:
            values.update(replay.opportunities(start, method, reference))
        if values != row:
            raise ValueError(f"Different attainable lengths at {n}")
    for row, n in zip(records(case.out / "width_sample.tsv"), expected, strict=True):
        if int(row["number"]) != n:
            raise ValueError("Incorrect width sample")
        replay.widths(replay.ref.locate(n), int(row["training"]), int(row["article"]))
    print("Independent checks passed at", len(expected), "openings")


if __name__ == "__main__":
    verify(parse(__doc__))
