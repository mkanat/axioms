# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Test the checks on fabricated articles without touching a downloaded corpus."""

from __future__ import annotations

import shutil
import subprocess
import unittest
from array import array
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, ClassVar, override

from ai.training.prose.live.engine import Reader
from ai.training.prose.live.write import Length, write
from ai.training.prose.run import compile_program
from ai.training.prose.scale.checks.census import Census, Support
from ai.training.prose.scale.checks.cohort import drawn, members, page_stream
from ai.training.prose.scale.checks.openings import number, requests

if TYPE_CHECKING:
    from ai.training.prose.live.names import Words

GROUPS = (0, 8, 4)
NAMES = ("karlin", "velm", "dorel")
ADDED = ("qurin", "456", "(", "ß".casefold(), "unrecorded")
PREFIX = "the bell at {} rang . in the morning"


def ordered(root: Path, *, extended: bool) -> list[tuple[int, Words]]:
    """Write the same rows twice with different IDs, one preserving unused entries."""
    raw = []
    for i, key in enumerate(NAMES):
        line = PREFIX.format(key) + f" {key} was moved to the gate ."
        raw.append((i, line))
        # A twice-used donor needs more than 6,200 positions to qualify.
        raw.extend([(i, "near the banks of the river .")] * 330)
    vocab = sorted({w for _, line in raw for w in line.split()})
    if extended:
        vocab = [*ADDED, *reversed(vocab)]
    labels = ["", *vocab]
    index = {w: i for i, w in enumerate(labels)}
    entries = [(page, tuple(index[x] for x in line.split())) for page, line in raw]
    text = [0, 0]
    starts = [2]
    for _, words in entries:
        text.extend((*words, 0))
        starts.append(len(text))
    positions = sorted(
        (j for j, w in enumerate(text) if w),
        key=lambda j: (text[j], text[j - 1], text[j - 2] if text[j - 1] else 0, j),
    )
    counts = [0]
    by_word = Counter(text)
    for i in range(len(labels)):
        counts.append(counts[-1] + (by_word[i] if i else 0))
    folder = root / "links" / "index"
    folder.mkdir(parents=True)
    for name, values in (
        ("text", text),
        ("starts", starts),
        ("positions", positions),
        ("counts", counts),
    ):
        (folder / name).write_bytes(array("I", values).tobytes())
    (folder / "words").write_text("\n".join(labels) + "\n", encoding="utf-8")
    for sub in ("returns", "train", "scale", "live"):
        (root / "prose" / sub).mkdir(parents=True)
    meta = root / "prose" / "train"
    (meta / "pages").write_bytes(array("I", (key for key, _ in entries)).tobytes())
    (meta / "letters").write_bytes(bytes(w.isalpha() for w in labels))
    (root / "prose" / "scale" / "groups").write_bytes(bytes(GROUPS))
    return entries


class Index(unittest.TestCase):
    """Distinguish actual evidence from arbitrary numbering and verify every site."""

    base: ClassVar[Path]
    extended: ClassVar[Path]
    rows: ClassVar[list[tuple[int, Words]]]
    compact: ClassVar[Reader]
    sparse: ClassVar[Reader]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile the small readers once for both vocabularies."""
        parent = Path(cls.enterClassContext(TemporaryDirectory()))
        cls.base, cls.extended = parent / "a", parent / "b"
        cls.rows = ordered(cls.base, extended=False)
        ordered(cls.extended, extended=True)
        for program in ("returns/previous", "live/inspect", "live/joint"):
            binary = compile_program(program, cls.base)
            shutil.copy(binary, cls.extended / "prose" / program)
        for root in (cls.base, cls.extended):
            subprocess.run(
                [root / "prose/returns/previous", root], check=True, capture_output=True
            )
        cls.compact = cls.enterClassContext(Reader(prepared=cls.base))
        cls.sparse = cls.enterClassContext(Reader(prepared=cls.extended))

    def test_transfer(self) -> None:
        """A new alphabetic spelling can move where a new number cannot."""
        for r in (self.compact, self.sparse):
            replies = {}
            for token in ("qurin", "456"):
                e = r.inspect(r.names.encode(PREFIX.format(token)))
                d = r.decide(e, "confirmed")
                replies[token] = r.names.show(d.reply)
            self.assertEqual(replies["qurin"], "qurin was moved to the gate")
            self.assertEqual(replies["456"], "karlin was moved to the gate")
        for token in ADDED:
            x = self.compact.names.number(token)
            self.assertGreaterEqual(x, self.compact.names.known)
            y = self.sparse.names.number(token)
            self.assertLess(y, self.sparse.names.known)
            self.assertEqual(self.sparse.counts[y + 1], self.sparse.counts[y])
            self.assertEqual(
                self.compact.names.letters[x], self.sparse.names.letters[y]
            )

    def test_drafts(self) -> None:
        """A different ID can neither change a tie nor create an earlier witness."""
        for prefix in (
            PREFIX.format("Qurin"),
            PREFIX.format("456"),
            PREFIX.format("ß"),
            "the bell at Qurin",
            "the bell at (",
            "in the morning",
            "unrecorded",
            "gate .",
        ):
            for name in (
                "one",
                "confirmed",
                "text",
                "text_col",
                "joint",
                "history",
                "short_one",
            ):
                paths = []
                for r in (self.compact, self.sparse):
                    given = r.names.encode(
                        "the bell at qurin suddenly fell through a narrow door ."
                    )
                    draft = write(
                        r,
                        r.names.encode(prefix),
                        name,
                        earlier=(given,),
                        length=Length(24, 6),
                    )
                    detail = [
                        (s.evidence.one, s.decision.origin, s.decision.via)
                        for s in draft.steps
                    ]
                    paths.append((draft.stop, r.names.show(draft.words), detail))
                self.assertEqual(paths[0], paths[1], (prefix, name))

    def test_postings(self) -> None:
        """Reject a duplicate, an incorrect alphabet and a corrupted link."""
        binary = compile_program("scale/checks/verify", self.base)
        for root in (self.base, self.extended):
            subprocess.run([binary, "index", root], check=True, capture_output=True)
        scratch = Path(self.enterContext(TemporaryDirectory())) / "bad"
        shutil.copytree(self.base, scratch)
        for name in (
            "links/index/positions",
            "prose/returns/bits",
            "prose/train/letters",
            "links/index/starts",
        ):
            f = scratch / name
            good = f.read_bytes()
            if name.endswith("positions"):
                bad = good[:4] + good[:4] + good[8:]
            elif name.endswith("starts"):
                bad = b""
            else:
                bad = bytes([good[0] ^ 1]) + good[1:]
            f.write_bytes(bad)
            p = subprocess.run(
                [binary, "index", scratch], capture_output=True, check=False
            )
            self.assertEqual(p.returncode, 1, (name, p.stderr))
            f.write_bytes(good)

    def test_all_intervals(self) -> None:
        """Check all short intervals plus an impossible interval and unknown spelling."""
        vocab: set[Words] = {(987654,), (1, 987654)}
        for _, row in self.rows:
            text = (*row, 0)
            for i in range(len(row)):
                vocab.update(
                    text[i : i + d] for d in range(1, min(8, len(text) - i + 1))
                )
        scopes = sorted(vocab)
        folder = Path(self.enterContext(TemporaryDirectory()))
        inputs = folder / "queries.txt"
        with inputs.open("w", encoding="ascii") as stream:
            for sequence in scopes:
                print(*sequence, file=stream)
        binary = compile_program("scale/checks/count", self.base)
        subprocess.run([binary, self.base, inputs, folder / "counts.tsv"], check=True)
        observed = Census(folder)
        for slot, g in enumerate(scopes):
            p = 2
            hits = []
            for page, row in self.rows:
                text = (*row, 0)
                for i in range(len(row)):
                    if text[i : i + len(g)] == g:
                        hits.append((page, p + i))
                p += len(text)
            expected = Support(
                len(hits), len({k for k, _ in hits}), hits[0][1] if hits else 0
            )
            self.assertEqual(observed.count(slot, "full"), expected, g)
            for tag in ("a4096", "b8", "a2", "b2"):
                seen = {
                    k
                    for k, p in hits
                    if (tag == "a2" and k in {0, 2})
                    or (tag in {"b8", "b2"} and k == 1)
                    or (tag == "a4096" and k == 0)
                }
                self.assertEqual(observed.count(slot, tag).pages, len(seen), g)


class Sampling(unittest.TestCase):
    """Check disjoint page selection and exact handling of short texts."""

    def test_membership(self) -> None:
        """Reconstruct each draw directly from the low bits in the allocation key."""
        for i in range(1, 4097):
            x = (
                int.from_bytes(
                    sha256(f"scale.prose.train.{i}".encode()).digest(), "big"
                )
                % 4096
            )
            for pilot, sizes in (
                (True, (128, 32, 8, 4, 2)),
                (False, (4096, 512, 64, 8, 2)),
            ):
                expected = [
                    idx + (5 if x >= 2048 else 0)
                    for idx, n in enumerate(sizes)
                    if x % 2048 < 4096 // n
                ]
                self.assertEqual(list(members(drawn(i, pilot=pilot))), expected)

    def test_short(self) -> None:
        """Include every position of articles below the dense sample size."""
        key = next(i for i in range(1, 10000) if number("dense", i) % 16 == 0)
        self.assertFalse(list(requests(key, [])))
        for n in range(1, 42):
            widths = [1] * n
            got = list(requests(key, widths))
            self.assertEqual(len(got), min(n, 12))
            self.assertEqual(sum("main" in kinds for _, _, _, kinds in got), 1)
            self.assertTrue(all(j == r and cut == 1 for j, r, cut, _ in got))

    def test_leak(self) -> None:
        """Changing the content label cannot let one article appear in two partitions."""
        base = Path(self.enterContext(TemporaryDirectory()))
        (base / "links").mkdir()
        row = "1\t12\t0\t1\t0\t0\tarticle\t-\n"
        for split, body in (("train", row + row), ("test", row)):
            (base / "links" / f"{split}.pages").write_text(body, encoding="ascii")
            with self.assertRaises(ValueError):
                list(page_stream(base, split))
