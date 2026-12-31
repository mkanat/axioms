# ruff: file-ignore[pytest-unittest-assertion]
"""Check every allowed return width and position by constructing the replies as lists."""

from __future__ import annotations

import itertools
import subprocess
import unittest
from array import array
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, ClassVar, override

from ai.training.prose.returns.report import read, verify
from ai.training.prose.run import compile_program

if TYPE_CHECKING:
    from collections.abc import Iterable

RESULT = Struct("<6I4B21I")
NA = (1 << 32) - 1
type Seq = tuple[int, ...]


def save(path: Path, values: Iterable[int]) -> None:
    """Encode a small numeric input."""
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_bytes(array("I", values).tobytes())


def six(a: Seq) -> Seq:
    """Pad a through-End answer with zeros."""
    return (*a, 0, 0, 0, 0, 0, 0)[:6]


def answer(i: int, h: int, w: int, v: int, extra: int) -> dict[str, Seq]:
    """Separate the full spans before truncating at six positions."""
    a = (3, 4)
    x = tuple(range(111 + i, 111 + i + w))
    y = tuple(range(21, 21 + v))
    middle = (5, 6, 7)
    left = tuple(range(31, 31 + h))
    right = tuple(range(41, 41 + extra))
    prompt = a + x + middle
    adjacent = left[:-1] + x + left[-1:] + right if left else right[:1] + x + right[1:]
    return {
        "prompt": prompt,
        "site": a + y + middle,
        "donor": left + y + right,
        "chosen": left + x + right,
        "adjacent": adjacent,
        "start": left + prompt[:w] + right,
        "shift": left + x[1:] + middle[:1] + right,
    }


CASES = list(itertools.product(range(6), range(1, 6), range(1, 6), (0, 1, 7)))


def make(root: Path, method: str) -> dict[str, int]:
    """Put each alternative in the reference in turn, using the identical writer."""
    data = root / "prose"
    (data / "returns").mkdir(parents=True, exist_ok=True)
    train = [0, 0]
    train_start = [2]
    target = [0, 0]
    starts = [2]
    lengths = []
    ballots = []
    earned = dict.fromkeys(("chosen", "adjacent", "donor", "start", "shift"), 0)
    with (data / "returns" / "dev.one.all").open("wb") as file:
        for i, (h, w, v, n) in enumerate(CASES):
            a = answer(i, h, w, v, n)
            prompt = a["prompt"]
            ref = a[method]
            k = len(target) - 2 - i + len(prompt) - 1
            train.extend(a["site"])
            p = len(train) - 1
            train.extend(a["donor"])
            train.append(0)
            train_start.append(len(train))
            target.extend(prompt + ref)
            target.append(0)
            starts.append(len(target))
            lengths.extend(
                1 if j >= 6 else NA for j in reversed(range(len(prompt) + len(ref)))
            )
            raw = six(a["donor"])
            chosen = six(a["chosen"])
            file.write(
                RESULT.pack(
                    k,
                    p,
                    2,
                    train_start[-2] + 2,
                    2,
                    0,
                    w,
                    v,
                    h,
                    3,
                    1,
                    1,
                    1,
                    *chosen,
                    *raw,
                    *chosen,
                )
            )
            ballots.extend((0,) * 8 * len(prompt[:-1]))
            ballots.extend((3, 1, 1, p, 1, p, 1, 0))
            ballots.extend((0,) * 8 * len(ref))
            for name in earned:
                earned[name] += six(ref) == six(a[name])
    save(root / "links" / "index" / "text", train)
    save(root / "links" / "index" / "starts", train_start)
    save(root / "links" / "index" / "counts", [0] * 61)
    save(data / "dev" / "text", target)
    save(data / "dev" / "starts", starts)
    save(data / "dev" / "pages", (i // 6 for i in range(len(CASES))))
    (data / "dev" / "letters").write_bytes(bytes([0] + [1] * 600))
    for kind in ("one", "three"):
        save(data / "literal" / f"dev.{kind}", ballots)
    save(data / "overlap" / "dev.six", lengths)
    save(data / "overlap" / "dev.rows", [0] * 2 * len(CASES))
    return earned


class TestControls(unittest.TestCase):
    """Check each score via the compiled join and a separate Python spelling."""

    emit: ClassVar[Path]
    detail: ClassVar[Path]
    common: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Compile the writer and both scorers once."""
        tmp = TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        base = Path(tmp.name)
        cls.emit = compile_program("returns/emit", base)
        cls.detail = compile_program("returns/details", base)
        cls.common = compile_program("score", base)

    def test_controls(self) -> None:
        """Try an earlier End as well as a return reaching beyond six."""
        for method in ("chosen", "donor", "adjacent", "start", "shift"):
            with self.subTest(method=method), TemporaryDirectory() as tmp:
                root = Path(tmp)
                expected = make(root, method)
                path = root / "out"
                common: list[Path | str] = [root, "dev", "one", "all", path]
                subprocess.run([self.emit, *common], check=True, capture_output=True)
                detailed = read([self.detail, *common])
                verify(detailed, read([self.common, root, "dev", "one", "file", path]))
                counts = {
                    d["method"]: int(d["full"])
                    for d in detailed
                    if d["group"] == "issued"
                }
                self.assertEqual(counts[method], len(CASES))
                for key, n in expected.items():
                    self.assertEqual(counts[key], n)
