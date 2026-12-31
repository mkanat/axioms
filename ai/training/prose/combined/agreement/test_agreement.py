# ruff: file-ignore[pytest-unittest-assertion]
"""Check first and later positions separately with planted independent votes."""

from __future__ import annotations

import subprocess
import unittest
from collections import defaultdict
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import NamedTuple

from ai.training.prose.combined.test_combined import (
    BASE,
    END,
    LABELS,
    LEDGER,
    PRIOR,
    SAME_FIRST,
)
from ai.training.prose.run import compile_program

LOCAL = Struct("<44I")
LITERAL = Struct("<8I")
type Words = tuple[int, ...]
SHORT = (7,) * 6
LONG = (8,) * 6
DEFAULT = (9,) * 6
ALT = (10,) * 6
CHANGED = (11,) * 6
SUPPORT = "returns/shorter/dev.replies"


class Test(NamedTuple):
    """Explicit expected decisions for each independent question."""

    tag: int
    reply: Words
    whole_tag: int
    whole: Words
    direct: bool = False
    joint: bool = False
    echo: bool = False
    different: bool = False
    stop: bool = False
    extra: bool = False
    move: bool = False
    trained: Words = BASE
    local: Words = BASE
    revise: Words = ()


CASES = (
    Test(0, DEFAULT, 0, DEFAULT),
    Test(3, BASE, 3, BASE, direct=True),
    Test(6, BASE, 6, BASE, joint=True),
    Test(3, BASE, 3, BASE, direct=True, joint=True),
    Test(6, BASE, 6, BASE, direct=True, joint=True, echo=True),
    Test(0, END, 0, END, direct=True, joint=True, stop=True),
    Test(3, BASE, 2, SHORT, direct=True, extra=True),
    Test(1, LONG, 1, LONG, direct=True, joint=True, move=True),
    Test(7, BASE, 7, BASE, trained=ALT),
    Test(0, DEFAULT, 0, DEFAULT, trained=ALT, local=ALT),
    Test(7, ALT, 7, ALT, local=ALT),
    Test(8, BASE, 8, BASE, trained=ALT, local=CHANGED, revise=BASE),
    Test(0, DEFAULT, 0, DEFAULT, trained=ALT, local=CHANGED, revise=ALT),
    Test(7, ALT, 0, DEFAULT, local=ALT, different=True),
    Test(0, DEFAULT, 7, SAME_FIRST, local=SAME_FIRST),
    Test(
        8,
        (10, 11, 11, 11, 11, 11),
        8,
        (10, 11, 11, 11, 11, 11),
        local=ALT,
        revise=(10, 11, 11, 11, 11, 11),
    ),
)


def make(folder: Path) -> None:
    """No text files or outcomes exist. Write observed offers and eligibility data."""
    sources: dict[str, bytearray] = defaultdict(bytearray)
    for source in (
        *[s for pairs in LABELS for s in pairs],
        SUPPORT,
        "history/dev.J-full",
        "history/dev.T-any",
        "history/dev.J-elected",
    ):
        sources[source] = bytearray()
    for i, q in enumerate(CASES):
        col = SAME_FIRST if q.different else BASE
        sources["combined/dev.prior"].extend(
            PRIOR.pack(*BASE, *col, *(BASE if q.echo else LONG), 0)
        )
        n = 3 if q.direct else 0
        sources["history/dev.local"].extend(LOCAL.pack(*([0] * 16), n, *([0] * 27)))
        sources["literal/dev.one"].extend(LITERAL.pack(3, *([0] * 7)))

        def add(keys: tuple[str, ...], words: Words, k: int = i) -> None:
            for path in keys:
                sources[path].extend(LEDGER.pack(k, *words))

        add(LABELS[0], END if q.stop else DEFAULT)
        if q.move:
            add((*LABELS[1], SUPPORT), LONG)
        elif q.extra:
            add((SUPPORT,), SHORT)
        if q.joint:
            add(LABELS[6], BASE)
        if q.trained != BASE:
            add(("history/dev.T-any",), q.trained)
        if q.local != BASE:
            add(("history/dev.J-full",), q.local)
        if q.revise:
            add(("history/dev.J-elected",), q.revise)
    for name, raw in sources.items():
        p = folder / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(raw)


class Corroboration(unittest.TestCase):
    """Require agreement to have an effect even in absence of an overlay."""

    def test_fixed(self) -> None:
        """Try contradictory votes and compare the reasons, replies and eligibility."""
        with TemporaryDirectory() as d:
            base = Path(d)
            scope = "combined/agreement/"
            active = compile_program(scope + "active", base)
            program = compile_program(scope + "write", base)
            make(base / "prose")
            where = active.parent / "dev.active"
            subprocess.run(
                [active, base, "dev", "full", where], capture_output=True, check=True
            )
            self.assertEqual(
                where.read_bytes(), bytes(3 * int(q.direct) for q in CASES)
            )
            subprocess.run(
                [program, base, "dev", "full", base], capture_output=True, check=True
            )
            for key in ("next", "six"):
                moves = {
                    i: tuple(v)
                    for i, *v in LEDGER.iter_unpack((base / key).read_bytes())
                }
                actions = (base / (key + ".actions")).read_bytes()
                for i, q in enumerate(CASES):
                    whole = key == "six"
                    before = BASE if whole or not q.different else SAME_FIRST
                    self.assertEqual(
                        actions[i], q.whole_tag if whole else q.tag, (key, i)
                    )
                    self.assertEqual(
                        moves.get(i, before), q.whole if whole else q.reply, (key, i)
                    )
