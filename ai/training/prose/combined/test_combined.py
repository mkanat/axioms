# ruff: file-ignore[pytest-unittest-assertion]
"""Check the combined writer on competing alternatives with no training or target prose."""

from __future__ import annotations

import subprocess
import unittest
from itertools import product
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory

from ai.training.prose.run import compile_program

PRIOR = Struct("<19I")
LEDGER = Struct("<7I")
BASE = (21, 22, 23, 24, 25, 26)
SAME_FIRST = (21, 20, 19, 18, 17, 16)
END = (0,) * 6
LABELS = (
    ("literal/dev.strong_next", "literal/dev.strong_six"),
    ("returns/support/dev.whole.replies", "returns/support/dev.column.replies"),
    ("history/dev.sixchange", "history/dev.change"),
    ("opening/dev.primary", "opening/dev.column"),
    ("history/dev.J-rest",),
    ("partners/dev.agreement",),
    ("joint/dev.next", "joint/dev.six"),
    ("history/dev.J-both",),
)


def example(number: int) -> tuple[bytes, tuple[int, ...], int, int]:
    """Cross every combination of active sources with the visible switches."""
    visible, active = divmod(number, 256)
    early, echo, diff, stop, unchanged = (bool(visible & 1 << k) for k in range(5))
    following = tuple(k if active & 1 << (k - 1) else 0 for k in range(1, 9))
    space = PRIOR.pack(
        *BASE,
        *(SAME_FIRST if diff else BASE),
        *((3,) * 6 if echo else BASE),
        int(early),
    )

    def winner(*, whole: bool) -> int:
        if stop and following[0]:
            return 1
        for k in following[1:]:
            if not k or (k == 3 and echo) or (k == 4 and not early):
                continue
            if whole and (k == 6 or (diff and k in {5, 8})):
                continue
            if not whole and unchanged and k == 2:
                continue
            return k
        return 1

    return space, following, winner(whole=False), winner(whole=True)


def prior(root: Path) -> tuple[bytes, bytes]:
    """Make the miniature files and collect the expected decision at each cut."""
    contents = bytearray()
    files = [bytearray() for _ in LABELS]
    next_word = bytearray()
    complete = bytearray()
    for visible, mask in product(range(32), range(256)):
        n = visible * 256 + mask
        space, following, a, b = example(n)
        contents.extend(space)
        next_word.append(a)
        complete.append(b)
        for k in following:
            if k:
                reply = (k,) * 6
                if k == 1 and visible & 8:
                    reply = END
                if k == 2 and visible & 16:
                    reply = SAME_FIRST
                files[k - 1].extend(LEDGER.pack(n, *reply))
    for group, source in zip(LABELS, files, strict=True):
        for suffix in group:
            path = root / "prose" / suffix
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_bytes(source)
    (root / "prose" / "combined" / "dev.prior").write_bytes(contents)
    return bytes(next_word), bytes(complete)


class TestDecisions(unittest.TestCase):
    """Verify decisions at End, across repetitions and when only later positions differ."""

    def test_priority(self) -> None:
        """Both questions receive all 8,192 cases with the same prior ballots."""
        with TemporaryDirectory() as d:
            base = Path(d)
            program = compile_program("combined/write", base)
            a, b = prior(base)
            subprocess.run(
                [program, base, "dev", "full", base], capture_output=True, check=True
            )
            self.assertEqual((base / "next.decisions").read_bytes(), a)
            self.assertEqual((base / "six.decisions").read_bytes(), b)
            # Introduce a duplicate request. It must not silently hide subsequent votes.
            path = base / "prose" / LABELS[-1][0]
            path.write_bytes(path.read_bytes() * 2)
            result = subprocess.run(
                [program, base, "dev", "full", base], capture_output=True, check=False
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"excess", result.stderr)
