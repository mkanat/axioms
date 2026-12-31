"""Independently reproduce the decision, spelling, overlap and paired totals."""

from __future__ import annotations

import argparse
import csv
from bisect import bisect_right
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import mapped
from ai.training.prose.returns.shorter.run import directory
from ai.training.prose.run import home

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

type Words = tuple[int, ...]
type Cells = memoryview[int]


def words(path: Path) -> Cells:
    """Borrow a table as unsigned little-endian integers."""
    return memoryview(mapped(path) if path.stat().st_size else b"").cast("I")


def ledger(path: Path, width: int) -> Iterator[Words]:
    """Read fixed-width rows and reject repeats."""
    table = words(path)
    previous = -1
    for p in range(0, len(table), width):
        entry = tuple(table[p : p + width])
        if len(entry) != width or entry[0] <= previous:
            raise ValueError(f"Invalid ordering in {path}")
        yield entry
        previous = entry[0]


def after(text: Cells, position: int) -> Words:
    """Read six real positions or pad through End."""
    result: list[int] = []
    for x in text[position : position + 6]:
        if not x:
            break
        result.append(x)
    return tuple(result + [0] * (6 - len(result)))


class Review:
    """Use the raw votes and article counts without calling a decision function."""

    def __init__(self, split: str, *, pilot: bool) -> None:
        """Map the original votes, training text and visible positions."""
        root = home(pilot=pilot)
        self.output = directory(pilot=pilot)
        self.split = split
        self.data = root / "prose"
        self.train = words(root / "links" / "index" / "text")
        self.prompt = words(self.data / split / "text")
        self.starts = words(self.data / split / "starts")
        self.one = words(self.data / "literal" / f"{split}.one")
        self.three = words(self.data / "literal" / f"{split}.three")
        self.rows = [s - r - 2 for r, s in enumerate(self.starts)]
        self.base = self.data / "returns"
        self.earlier = {
            a[0]: a[1:]
            for a in ledger(self.base / "support" / f"{split}.whole.replies", 7)
        }
        self.proof: dict[int, Words] = {}
        self.long: dict[int, Words] = {}
        self.short: dict[int, Words] = {}

    def file(self, suffix: str) -> Path:
        """Return the private path for a study table."""
        return self.output / f"{self.split}.{suffix}"

    def render(self, d: Words, c: int) -> Words:
        """Verify both uses and align by hand, including a partial last X."""
        number, p, x, y, _, _, packed = d
        w, v, h, _ = packed.to_bytes(4, "little")
        row = bisect_right(self.rows, number) - 1
        cut = number + row + 3
        a = self.starts[row] + x
        if a + w + c > cut or y + v + c > p + 1:
            raise ValueError("Hidden earlier position")
        t = self.train
        later = p + 1 + h
        if (
            self.prompt[a - 1] != t[y - 1]
            or self.prompt[a + w] != t[y + v]
            or t[y : y + v] != t[later : later + v]
            or t[p + 1 - c : p + 1] != self.prompt[cut - c : cut]
            or (a + w + c == cut) != (y + v + c == p + 1)
        ):
            raise ValueError("Misaligned donor")
        moved = tuple(t[p + 1 : later]) + tuple(self.prompt[a : a + w])
        return (moved + after(t, later + v))[:6]

    @staticmethod
    def move(forward: Cells, reverse: Cells, fixed: Cells) -> bool:
        """Recover the two directions of support from integer cells."""
        for start, origin in ((1, 2), (12, 129)):
            cells = reverse[start : start + 11]
            if (
                cells[2] != forward[origin + 9]
                or cells[9] != forward[origin + 27]
                or not cells[0] >= cells[1] >= max(cells[2:9])
                or cells[8] < max(cells[9:])
            ):
                raise ValueError("Inconsistent counts")
        observed = forward[20] or forward[56]
        tied = fixed[3] and fixed[2] > fixed[5]
        ordinary = reverse[3] * 2 > reverse[2] and not reverse[4]
        spaced = reverse[10] * 2 > reverse[9] and reverse[10] > reverse[11]
        return (observed and not tied) or ordinary or spaced

    @staticmethod
    def permitted(packed: int, varied: int) -> bool:
        """Recover the original support decision."""
        w, v, _, flags = packed.to_bytes(4, "little")
        return flags == 3 or (w == v and flags != 0) or varied == 3

    def longer(self) -> None:
        """Replay every acceptance and refusal on One nominations."""
        votes = words(self.base / f"{self.split}.one.all")
        related = words(self.base / "support" / f"{self.split}.whole")
        fixed = words(self.base / "fixed" / f"{self.split}.whole.facts")
        forward = words(self.file("facts"))
        reverse = words(self.file("reverse"))
        k = 0
        total = 0
        for offset in range(0, len(votes), 28):
            if not votes[offset + 9] & 1:
                continue
            i = votes[offset]
            p = k * 255
            f = k * 19
            r = k * 23
            g = k * 6
            k += 1
            if {i, forward[p], reverse[r], fixed[f], related[g]} != {i}:
                raise ValueError("Misaligned ballots")
            permitted = self.permitted(votes[offset + 6], related[g + 4])
            if permitted != (i in self.earlier):
                raise ValueError("Prior writer changed")
            if permitted:
                total += 1
                if tuple(votes[offset + 10 : offset + 16]) != self.earlier[i]:
                    raise ValueError("Prior ballot changed")
                continue
            if self.move(forward[p : p + 255], reverse[r : r + 23], fixed[f : f + 19]):
                self.long[i] = tuple(votes[offset : offset + 7])
                # Full frame, following Mass with support, distance, or lead.
                block = next(b for b in (20, 56, 29, 11) if forward[p + b])
                self.proof[i] = tuple(forward[p + block + 1 : p + block + 9])
        if k * 255 != len(forward) or total != len(self.earlier):
            raise ValueError("Missing ballots")

    def shorter(self) -> None:
        """Replay the shorter-origin decision from raw utterance positions."""
        items = words(self.file("reopened"))
        for j in range(27, len(items), 58):
            i = items[j]
            if not items[j + 21] or i in self.earlier:
                continue
            offset = 8 * i
            a = self.one[offset]
            b = self.three[offset]
            if items[j + 16] <= self.three[offset + 4]:
                continue
            p = items[j + 1]
            x = items[j + 2]
            w, _, h, _ = items[j + 6].to_bytes(4, "little")
            start = self.rows[bisect_right(self.rows, i) - 1]
            before = start + x + w + a <= i + 1
            u = self.one[offset + 3]
            if a == b + 1 or (
                before
                and self.train[p + 1 : p + 1 + h] == self.train[u + 1 : u + 1 + h]
            ):
                self.short[i] = tuple(items[j : j + 7])
                self.proof.setdefault(i, tuple(items[j + 17 : j + 25]))

    def check(self) -> None:
        """Validate ordering, candidate provenance, spelling and prior preservation."""
        self.longer()
        self.shorter()
        final = dict(self.earlier)
        for name, expected in (
            ("independent", self.short),
            ("additions", self.short | self.long),
        ):
            count = 0
            for item in ledger(self.file(name), 15):
                i = item[0]
                first = name == "additions" and i in self.long
                c = self.one[8 * i] if first else self.three[8 * i]
                if (
                    expected[i] != item[:7]
                    or item[13] != int(not first)
                    or self.render(expected[i], c) != item[7:13]
                ):
                    raise ValueError(f"Inconsistent {name} at {i}")
                if name == "additions":
                    final[i] = item[7:13]
                count += 1
            if count != len(expected):
                raise ValueError(f"Missing {name}")
        if {x[0]: x[1:] for x in ledger(self.file("replies"), 7)} != final:
            raise ValueError("Sealed replies disagree")
        self.traces()
        self.totals(final)
        self.check_follow()
        self.check_timing()
        self.check_labels()
        print(
            len(self.long),
            "longer,",
            len(self.short),
            "shorter,",
            len(self.long.keys() & self.short.keys()),
            "both,",
            len(final),
            "replies reproduced",
        )

    def continuation(self, x: Words, mark: Words, *, repeat: bool) -> tuple[Words, int]:
        """Read the training phrase and its tail independently up to 24."""
        p, y, v, h = mark
        phrase = self.train[y : y + v]
        end = p + 1 + h
        if self.train[end : end + v] != phrase:
            raise ValueError("Incomplete second use")
        draft = [*self.train[p + 1 : end], *x]
        end += v
        extra = 0
        while len(draft) < 24 and self.train[end]:
            if repeat and len(draft) >= 6 and self.train[end : end + v] == phrase:
                draft.extend(x)
                end += v
                extra += 1
            else:
                draft.append(self.train[end])
                end += 1
        return tuple((draft + [0] * 24)[:24]), extra

    def compare_tail(
        self, trace: Words, x: Words, donor: Words, *, repeat: bool
    ) -> None:
        """Rebuild the common interval including any exact earlier End."""
        signed, extra = self.continuation(x, donor, repeat=repeat)
        start = 36 if repeat else 12
        if signed != trace[start : start + 24] or (repeat and extra != trace[3]):
            raise ValueError("Changed extended words")
        common = 24
        for mark in (trace[4:8], trace[8:12]):
            if not mark[0]:
                continue
            other, _ = self.continuation(x, mark, repeat=repeat)
            for j, token in enumerate(other):
                if token != signed[j]:
                    common = min(common, j)
                    break
        if trace[1 + int(repeat)] != common:
            raise ValueError("Different witness agreement")

    def traces(self) -> None:
        """Verify both extensions from recorded positions."""
        proposals = ledger(self.file("additions"), 15)
        witnesses = ledger(self.file("trace"), 60)
        for item, trace in zip(proposals, witnesses, strict=True):
            i, p, x, y, _, _, packed = item[:7]
            w, v, h, _ = packed.to_bytes(4, "little")
            start = self.starts[bisect_right(self.rows, i) - 1] + x
            earlier = tuple(self.prompt[start : start + w])
            if i != trace[0] or not trace[4] or (item[13] and not trace[8]):
                raise ValueError("Missing original placement or witnesses")
            if trace[4:12] != self.proof[i]:
                raise ValueError("Different witness selected")
            if not item[7:13] == trace[12:18] == trace[36:42]:
                raise ValueError("Changed initial words in trace")
            for repeat in (False, True):
                self.compare_tail(trace, earlier, (p, y, v, h), repeat=repeat)

    def rows_in(self, name: str) -> Iterator[dict[str, str]]:
        """Read grouped outputs independently of the C++ writers."""
        with self.file(name + ".tsv").open(encoding="utf-8") as stream:
            yield from csv.DictReader(stream, delimiter="\t")

    def check_follow(self) -> None:
        """Compare complete-opening paired differences on two implementations."""
        fields = ("denominator", "checked", "prior", "gain", "loss", "up", "down")
        expected = {
            (r["group"], r["length"]): r
            for r in self.rows_in("survive")
            if r["group"] in {"all.end", "all.real", "changed.real", "changed.end"}
            and r["stride"] == "6"
            and int(r["length"]) >= 6
        }
        for r in self.rows_in("follow"):
            if (
                r["length"] == "6"
                and r["rule"] in {"stay", "recur", "agree", "agree_again"}
                and (r["better"], r["worse"]) != ("0", "0")
            ):
                raise ValueError("Changed initial six")
            k = r["group"], r["length"]
            if k not in expected or r["rule"] != "reopen":
                continue
            v = expected.pop(k)
            if r["correct"] != v["repeated"] or any(r[f] != v[f] for f in fields):
                raise ValueError(f"Continuation mismatch in {k}")
        if expected:
            raise ValueError("Missing follow-up comparisons")

    def check_timing(self) -> None:
        """Check that the initial six and agreement requirements are identical."""
        controls = {
            (r["group"], r["rule"], r["length"]): r
            for r in self.rows_in("follow")
            if r["rule"].startswith("require_")
        }
        for r in self.rows_in("follow"):
            if not r["rule"].startswith("verify_"):
                continue
            rule = r["rule"].replace("verify_", "require_")
            control = controls[(r["group"], rule, r["length"])]
            diff = int(r["wait_gain"]) - int(r["wait_loss"])
            if (
                r["starts"] != control["starts"]
                or int(r["correct"]) - int(control["correct"]) != diff
                or (r["length"] == "6" and (int(r["wait_gain"]) or int(r["wait_loss"])))
            ):
                raise ValueError("Different agreement requirements")

    def check_labels(self) -> None:
        """Reconcile the isolated link scorer with the plain-text controls."""
        measures = {
            r["group"]: r for k in ("bench", "measure") for r in self.rows_in(k)
        }
        aliases = {r["group"]: r for r in self.rows_in("aliases")}
        for name, source in (
            ("unrestricted", "one.unrestricted"),
            ("support", "one.supported"),
            ("added", "all.issued"),
            ("confirmation", "longer.issued"),
            ("proposal", "shorter.issued"),
        ):
            k = name + ".all"
            if k not in aliases and source not in measures:
                continue
            if any(aliases[k][c] != measures[source][c] for c in ("n", "X")):
                raise ValueError(f"Different link question counts for {name}")
        for whole, pieces in (
            ("combined", ("support", "added")),
            ("unrestricted", ("support", "confirmation", "declined")),
            ("added", ("confirmation", "proposal")),
        ):
            for column in ("n", "linked", "X", "same", "alias"):
                full = int(aliases.get(whole + ".all", {}).get(column, 0))
                total = sum(
                    int(aliases.get(p + ".all", {}).get(column, 0)) for p in pieces
                )
                if full != total:
                    raise ValueError("Inconsistent groups on reference side")
        references = {r["group"]: r for r in self.rows_in("references")}
        for r in self.rows_in("positions"):
            if not r["group"].endswith(".all") or not int(r["mass"]):
                continue
            s = references[r["group"]]
            if (r["mass"], r["both"]) != (s["n"], s["match"]):
                raise ValueError("Disagreement on equal displays")

    def totals(self, final: dict[int, Words]) -> None:
        """Only now read the author's text and compare paired counts."""
        all_counts: Counter[str] = Counter()
        additional: Counter[str] = Counter()
        for i, result in final.items():
            original = after(self.train, self.one[8 * i + 3] + 1)
            row = bisect_right(self.rows, i) - 1
            truth = after(self.prompt, i + row + 3)
            for n in (1, 6):
                if original[:n] == result[:n] or (n == 6 and not truth[-1]):
                    continue
                if result[:n] == truth[:n]:
                    key = f"win{n}"
                elif original[:n] == truth[:n]:
                    key = f"lose{n}"
                else:
                    continue
                all_counts[key] += 1
                if i not in self.earlier:
                    additional[key] += 1
        with self.file("score.txt").open(encoding="utf-8") as stream:
            common = next(csv.DictReader(stream, delimiter=" "))
        for key in ("win1", "lose1", "win6", "lose6"):
            if all_counts[key] != int(common[key]):
                raise ValueError(f"Incorrect shared count {key}")
        with self.file("survive.tsv").open(encoding="utf-8") as stream:
            for row_data in csv.DictReader(stream, delimiter="\t"):
                n = row_data["length"]
                first = n == "1" and row_data["group"] == "all.end"
                sixth = (
                    n == row_data["stride"] == "6" and row_data["group"] == "all.real"
                )
                if not first and not sixth:
                    continue
                if (
                    int(row_data["gain"]) != additional["win" + n]
                    or int(row_data["loss"]) != additional["lose" + n]
                ):
                    raise ValueError("Continuation totals disagree")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    options = parser.parse_args()
    Review(options.split, pilot=options.pilot).check()
