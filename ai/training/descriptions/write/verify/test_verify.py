# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Check the direct scans and replay awkward requests through the original writer."""

from __future__ import annotations

import io
import subprocess
import unittest
from array import array
from contextlib import redirect_stdout
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.descriptions.write.encode import encode
from ai.training.descriptions.write.run import command, issue
from ai.training.descriptions.write.verify import coordinates, full, indexed, raw
from ai.training.descriptions.write.verify.load import BLANK, PREFIX, Pairs, check_raw
from ai.training.descriptions.write.verify.positions import (
    Boundaries,
    Move,
    Proposal,
    Source,
    choose,
)
from ai.training.descriptions.write.verify.run import (
    Witnesses,
    compile_binary,
    run,
    scan,
)
from ai.training.descriptions.write.verify.votes import Answer, corroborated, nearest

if TYPE_CHECKING:
    from ai.training.descriptions.write.verify.positions import Words


type Rows = list[tuple[list[str], list[str]]]


def trial() -> tuple[Rows, Rows]:
    """Exercise rare changes alongside very common Collections and repeated words."""
    rng = Random(185)  # ruff: ignore[suspicious-non-cryptographic-random-usage] Reproducible fixture.
    examples: Rows = []
    for i in range(1000):
        source: list[str] = rng.choices("aabbcddeefgh", k=rng.randint(5, 35))
        short = rng.choices(source, k=rng.randint(1, 12))
        if i % 4 == 0:
            source[2] = f"new{i}"
            short.insert(1, source[2])
        examples.append((source, short))
    examples.append(([], []))
    examples.extend(
        [(["m", "n", "r", "t", "w", "y", "z", "x"], ["r", "w", "x"])] * 2300
    )
    examples.append((["unseen"] * 80, ["unseen"] * 60))
    prompts: Rows = []
    for i, (source, short) in enumerate(examples[:120]):
        changed = source.copy()
        for _ in range(1 + i % 3):
            j = rng.randrange(len(changed))
            changed[j : j + rng.randint(1, 4)] = rng.choices(
                ["a", "e", f"modified_{i}"], k=rng.randint(1, 6)
            )
        prompts.append((changed, short))
    prompts.extend(
        [
            ([], ["a", "b"]),
            (["novel"], ["unknown"]),
            (["m", "n", "r", "t", "w", "y"], ["r", "w"]),
            (["unseen"] * 120, ["unseen"] * 60),
        ]
    )
    return examples, prompts


def prepare(work: Path, rows: Rows, prompts: Rows) -> None:
    """Write a training index and both kinds of original reply ledgers."""
    index = work / "index"
    index.mkdir()
    pairs = [(" ".join(a), " ".join(b)) for a, b in rows]
    with redirect_stdout(io.StringIO()):
        encode(index, pairs)
    for j, role in enumerate(("first", "clean")):
        (work / f"train.{role}.txt").write_text(
            "".join(x[j] + "\n" for x in pairs), encoding="utf-8"
        )
    subprocess.run([command("sites", work), index], check=True, capture_output=True)
    for mode in ("blank", "prefix"):
        path = work / f"dev.{mode}.tsv"
        with path.open("w", encoding="utf-8") as out:
            for i, (paragraph, short) in enumerate(prompts):
                cuts = [0] if mode == "blank" else range(1, len(short) + 1)
                for k in cuts:
                    out.write(
                        f"{i}\t{k}\t{' '.join(paragraph)}\t{' '.join(short[:k])}\n"
                    )
        issue(work, path, work, "dev", mode)


def direct(query: Words, text: Words) -> list[list[int]]:
    """Find and rank every exact occurrence by literal forward comparison."""
    intervals: list[tuple[int, int, list[int]]] = []
    for i in range(len(query)):
        n = 0
        hits: list[int] = []
        for j, word in enumerate(text):
            if word != query[i]:
                continue
            k = 1
            while k < min(48, len(query) - i) and text[j + k] == query[i + k]:
                k += 1
            if k > n:
                hits.clear()
                n = k
            if k == n:
                hits.append(j)
        if n:
            intervals.append((i, n, hits))
    intervals.sort(key=lambda q: (-q[1], len(q[2]), q[0]))
    output: list[list[int]] = []
    for i, k, found in intervals[:64]:
        longest = k == intervals[0][1]
        if not longest and (k < 3 or k + 2 < intervals[0][1]):
            continue
        ordered = sorted(found, key=lambda p: text[p : min(p + 48, text.index(0, p))])
        take = min(len(ordered), 2048 if longest else 128)
        retained = sorted(ordered[j * len(ordered) // take] for j in range(take))
        output.append([i, k, len(ordered), *retained])
    return output


class Verify(unittest.TestCase):
    """Check independent scans against direct answers and the supplied writer."""

    def test_flanks(self) -> None:
        """Both ends can contribute a position around a two-to-one replacement."""
        visible = Boundaries((1, 4, 8))
        options = list(visible.intervals((1, 3, 6, 8), (3, 6)))
        self.assertEqual(choose(options), [Move(1, 1, 0, 1, 2, 2, 2)])
        self.assertFalse(choose(options, "equal"))
        self.assertFalse(choose(options, "more"))

    def test_shifted_positions(self) -> None:
        """A second placement can agree even after earlier changes differ in width."""
        visible = Boundaries((1, 7, 2, 3, 4, 5, 9, 6))
        first = Proposal(
            Source(0, 2, 3, 4, 2), visible, (1, 17, 27, 2, 3, 4, 5, 19, 6), (17, 27, 19)
        )
        second = Proposal(
            Source(1, 0, 0, 6, 2), visible, (1, 7, 2, 3, 4, 5, 29, 6), (7, 29)
        )
        self.assertTrue(first.reversible)
        self.assertEqual(first.new, (7, 9))
        self.assertEqual(second.new, first.new)
        self.assertEqual([move.d for move in first.steps], [0, 2])
        returning = coordinates.inverse(first.steps)
        self.assertEqual([move.d for move in returning], [0, 1])
        self.assertFalse(corroborated([first, first], first.new))
        self.assertTrue(corroborated([first, second], first.new))

    def test_origins(self) -> None:
        """Cross two equally strong placements of repeated X and Y."""
        old = (77, 1, 2, 90, 3, 4, 88, 5, 6, 90, 7, 8, 99)
        new = (101, 5, 6, 60, 7, 8, 102, 1, 2, 60, 3, 4, 103)
        forward = choose(sorted(Boundaries(new).intervals(old, (90,)), key=Move.rank))
        self.assertEqual(forward, [Move(9, 3, 0, 1, 1, 2, 2)])
        outcome = coordinates.measure(new, old, (90,), forward)
        self.assertTrue(outcome.restored)
        self.assertFalse(outcome.exact())
        self.assertEqual(outcome.expected, [Move(3, 9, 0, 1, 1, 2, 2)])
        self.assertEqual(outcome.selected, [Move(9, 3, 0, 1, 1, 2, 2)])
        self.assertEqual(list(outcome.conflicts()), ["positions"])

    def test_conflicts(self) -> None:
        """A competing occurrence can block a return or add an extra exchange."""
        old = (1, 2, 10, 3, 4, 5, 6, 11, 7, 8, 9)
        for word, short, blocked in ((20, (10,), True), (21, (10, 21), False)):
            new = (1, 2, 20, 3, 4, 5, 6, word, 7, 8, 9)
            forward = choose(
                sorted(Boundaries(new).intervals(old, short), key=Move.rank)
            )
            outcome = coordinates.measure(new, old, short, forward)
            self.assertFalse(outcome.restored)
            self.assertEqual(outcome.blocked(), blocked)
            self.assertEqual(list(outcome.conflicts()), ["flanks"] if blocked else [])

    def test_width_conflict(self) -> None:
        """Equal flanks can favor a shorter alternative on return."""
        old = (77, 1, 2, 10, 11, 3, 4, 88, 5, 6, 12, 7, 8, 99)
        new = (101, 1, 2, 20, 3, 4, 102, 5, 6, 20, 7, 8, 103)
        short = (10, 11)
        forward = choose(sorted(Boundaries(new).intervals(old, short), key=Move.rank))
        outcome = coordinates.measure(new, old, short, forward)
        self.assertFalse(outcome.restored)
        self.assertEqual(list(outcome.conflicts()), ["widths"])

    def test_two_intervals(self) -> None:
        """Two exchanges can return all words through a different decomposition."""
        old = (
            90,
            1,
            2,
            31,
            32,
            3,
            4,
            91,
            5,
            6,
            33,
            7,
            8,
            92,
            9,
            10,
            31,
            11,
            12,
            93,
            13,
            14,
            32,
            33,
            15,
            16,
            94,
        )
        new = (
            95,
            1,
            2,
            41,
            3,
            4,
            96,
            5,
            6,
            42,
            43,
            7,
            8,
            97,
            9,
            10,
            41,
            42,
            11,
            12,
            98,
            13,
            14,
            43,
            15,
            16,
            99,
        )
        short = (31, 32, 33)
        forward = choose(sorted(Boundaries(new).intervals(old, short), key=Move.rank))
        outcome = coordinates.measure(new, old, short, forward)
        self.assertEqual(outcome.changed, (41, 42, 43))
        self.assertEqual([m.v for m in outcome.expected], [1, 2])
        self.assertEqual([m.v for m in outcome.selected], [2, 1])
        self.assertTrue(outcome.restored)
        self.assertFalse(outcome.exact())

    def test_duplicate_vocabulary(self) -> None:
        """An extra ID for an existing Mass would split the evidence."""
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "words"
            path.write_bytes(b"\na\nb\na\n")
            with self.assertRaisesRegex(ValueError, "Repeated spelling"):
                raw.unique(path)

    def test_rejoin(self) -> None:
        """A final Mass can let two losing witnesses vote on the last position."""
        options: list[Words] = [(1, 2, 3), (1, 4, 3), (7, 2, 6), (8, 2, 6)]
        fallback = Answer("pass", ())
        self.assertEqual(nearest(options, (), fallback), Answer("end", (1, 2, 3)))
        self.assertEqual(
            nearest(options, (), fallback, reopen=True), Answer("end", (1, 2, 6))
        )
        self.assertEqual(nearest(options, (99,), fallback, reopen=True), fallback)

    def test_exhaustive_positions(self) -> None:
        """Enumerate all starts, including overlaps and the two sampling limits."""
        short = tuple(x for i in range(2200) for x in (1, 2, 3, 4, 5, 6 + i % 17, 0))
        text = (0, 0, *short, *([7] * 63), 0, 0, 1, 2, 3, 4, 5, 8, 9, 0)
        queries = [(1, 2, 3, 4, 5), (8, 9, 1, 2, 3, 4, 5, 8, 9), (7,) * 80, (320,), ()]
        with TemporaryDirectory() as tmp:
            work = Path(tmp)
            (work / "text").write_bytes(array("I", text).tobytes())
            output = scan(
                work, "search", work / "text", [" ".join(map(str, q)) for q in queries]
            )
            got: list[list[list[int]]] = [[] for _ in queries]
            for row in output.read_text(encoding="ascii").splitlines():
                n, i, k, count, *sites = map(int, row.split())
                got[n].append([i, k, count, *sorted(sites)])
        self.assertEqual(got, [direct(q, text) for q in queries])

    def test_index(self) -> None:
        """A duplicate site and a displaced row beginning both invalidate a table."""
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            index = base / "index"
            index.mkdir()
            with redirect_stdout(io.StringIO()):
                encode(index, [("q q", "x"), ("q", "x")])
            subprocess.run(
                [command("sites", base), index], check=True, capture_output=True
            )
            (base / "dev.blank.tsv").write_text("0\t0\t\t\n", encoding="utf-8")
            (base / "dev.evidence.tsv").touch()
            binary = compile_binary(base, "indexed")
            self.assertEqual(
                indexed.audit(base, base, "dev", base, binary)["retained"], 0
            )
            for filename in ("source/sites", "initial"):
                path = base / "index" / filename
                snapshot = path.read_bytes()
                path.write_bytes(snapshot[:4] + snapshot[:4] + snapshot[8:])
                with self.assertRaises(subprocess.CalledProcessError):
                    indexed.audit(base, base, "dev", base, binary)
                path.write_bytes(snapshot)

    def test_replay(self) -> None:
        """Send unseen IDs, long repetitions and blank openings through all rules."""
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            source, prompts = trial()
            prepare(base, source, prompts)
            index = base / "index"
            self.assertEqual(check_raw(index, Pairs(index), folder=base), len(source))
            raw_counts = raw.verify(index, rehearsal=False, base=base)
            self.assertEqual(raw_counts["articles"], len(source))
            self.assertEqual(raw_counts["eligible"], len(source) - 1)
            report = run(base, base, "dev", set(range(len(prompts))), base)
            binary = compile_binary(base, "indexed")
            sites = indexed.audit(base, base, "dev", base, binary)
            for key in (
                "paragraphs",
                "checked_positions",
                "retained",
                "sampled_intervals",
            ):
                self.assertEqual(report[key], sites[key])
            details, ids = full.prepare(base, base, base, "dev")
            other = full.replay(base, base, "dev", details, ids)
            returns = coordinates.run(base, base, "dev", base / "coordinates.tsv")
            counted = returns.rows[("retained", "any")]
            self.assertEqual(counted["changed"], report["moved"])
            self.assertEqual(
                counted["blocked_failure"] + counted["extra_failure"],
                report["rejected_reverse"],
            )
            self.assertEqual(
                other,
                {
                    k: v
                    for k, v in report.items()
                    if k not in {"sampled_intervals", "checked_positions"}
                },
            )
            self._check_disturbance(base, details, ids)
        self.assertEqual(report["blank_answers"], len(BLANK) * len(prompts))
        self.assertEqual(
            report["prefix_answers"],
            len(PREFIX) * sum(len(words) for _, words in prompts),
        )
        for field in (
            "multiple",
            "rejected_reverse",
            "literal_pass",
            "sampled_intervals",
            "unequal",
        ):
            self.assertGreater(report[field], 0)

    def _check_disturbance(
        self, base: Path, details: Path, ids: dict[str, int]
    ) -> None:
        """Reject malformed anchors and an altered return flag in an otherwise valid run."""
        pairs = Pairs(base / "index")
        group = Witnesses(pairs.prose.row(0))
        with self.assertRaisesRegex(ValueError, "stopped early"):
            full.check_anchor(pairs, group, (0, 0, 0, 1), 1)
        with self.assertRaisesRegex(ValueError, "past End"):
            full.check_anchor(pairs, group, (0, 0, 0, 48), 48)
        path = base / "dev.evidence.tsv"
        first, rest = path.read_text(encoding="ascii").split("\n", 1)
        fields = first.split("\t")
        fields[6] = str(1 - int(fields[6]))
        path.write_text("\t".join(fields) + "\n" + rest, encoding="ascii")
        with self.assertRaisesRegex(ValueError, "Different supporters"):
            full.replay(base, base, "dev", details, ids)
