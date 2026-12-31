"""Check whole-path support, repeated words, missing positions and blind controls."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]  # stdlib

from __future__ import annotations

import json
import unittest
from itertools import combinations, pairwise, product
from random import Random
from typing import TYPE_CHECKING

from ai.training.revisions.locations.construct import (
    confirm,
    enumerate_paths,
    feasible,
    paths,
    prepare,
    records,
    write,
)

if TYPE_CHECKING:
    from ai.training.revisions.locations.construct.paths import Text


def all_texts(x: Text, y: Text) -> tuple[set[Text], set[Text]]:
    """Enumerate actual whole strings directly from paired coordinate subsets."""
    strict: set[Text] = set()
    allowed: set[Text] = set()
    for width in range(min(len(x), len(y)), -1, -1):
        for old, visible in product(
            combinations(range(len(x)), width), combinations(range(len(y)), width)
        ):
            if [x[i] for i in old] != [y[j] for j in visible]:
                continue
            blocks: list[tuple[Text, Text]] = []
            for (a, i), (b, j) in zip(
                pairwise((-1, *old, len(x))),
                pairwise((-1, *visible, len(y))),
                strict=True,
            ):
                blocks.append((x[a + 1 : i] if j == b + 1 else (), y[b + 1 : j + 1]))
            strict.add(tuple(w for gap, word in blocks for w in gap + word))
            options = [(gap, ()) if gap else ((),) for gap, _ in blocks]
            allowed.update(
                tuple(
                    w
                    for gap, (_, word) in zip(choice, blocks, strict=True)
                    for w in gap + word
                )
                for choice in product(*options)
            )
        if strict:
            break
    return strict, allowed


class PathTests(unittest.TestCase):
    """Compare the compressed calculation to every actual path on short texts."""

    def test_every_subset(self) -> None:
        """Short exhaustive examples include ties, crossings and empty inputs."""
        rows = [s for n in range(6) for s in product((1, 2), repeat=n)]
        for x, y in product(rows, repeat=2):
            self.assertEqual(paths.analyze(x, y), enumerate_paths.oracle(x, y))

    def test_possible_text(self) -> None:
        """Count support cannot substitute for exact lexical possibility."""
        rows = [s for n in range(4) for s in product((1, 2), repeat=n)]
        longer = [s for n in range(6) for s in product((1, 2), repeat=n)]
        for x, y in product(rows, repeat=2):
            strict, allowed = all_texts(x, y)
            for reference in set(longer) | allowed:
                self.assertEqual(
                    feasible.possible(x, y, reference),
                    (
                        reference in strict,
                        reference in allowed,
                    ),
                )

    def test_repeated(self) -> None:
        """An identical reconstructed paragraph can have two placements."""
        x, y = (1, 2, 2, 3), (1, 2, 3)
        out = paths.analyze(x, y)
        self.assertEqual(out.mandatory, {1})
        self.assertEqual(out.optional, {0, 1})
        self.assertEqual(out.options[1], out.options[2])
        self.assertEqual(out.options[1], {(), (2,)})
        options = write.predict(x, y).choices()
        self.assertNotEqual(options["primary"], options["latest"])
        for rule in ("primary", "latest"):
            self.assertEqual(write.construct(y, options[rule]), x)
        self.assertFalse(options["all_agree"])

    def test_holes(self) -> None:
        """A whole Collection can supply zero or two positions, but never one."""
        out = paths.analyze((1, 1, 2), (2, 2))
        self.assertEqual(out.mandatory, {0, 2})
        self.assertEqual(out.optional, {0, 2})
        self.assertEqual(paths.analyze((1, 2), ()).optional, {0, 2})

    def test_leakage(self) -> None:
        """Removing a position must leave no hint that its spelling was ever there."""
        a = prepare.Row(12, 78, 1, 600, {1}, ("a", "b"), ("b", "c"))
        b = prepare.Row(15, 79, 0, 5, set(), ("d", "e"), ("e", "z"))
        self.assertEqual(a.prompt(), b.prompt())
        self.assertEqual(write.inputs(a.prompt()), ((1, 2), (2, 3)))
        _, y, ref, edits = records.identify(["a", "b"], ["b", "extra", "c"], (1,))
        self.assertEqual(y, (2, 3))
        self.assertEqual(ref, (2, 4, 3))
        self.assertEqual(edits, ((1, (4,)),))
        with self.assertRaises(ValueError):
            write.inputs("2 2 1 2 0 3")

    def test_equivariance(self) -> None:
        """Every named forecast must survive arbitrary consistent relabeling."""
        rng = Random(1355)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
        for _ in range(260):
            x = tuple(rng.choices(range(1, 6), k=rng.randrange(9)))
            y = tuple(rng.choices(range(1, 6), k=rng.randrange(9)))
            table = rng.sample(range(1, 100), k=6)
            old, new = (
                tuple(map(table.__getitem__, x)),
                tuple(map(table.__getitem__, y)),
            )
            data = write.predict(x, y)
            self.assertEqual(data, write.read(json.dumps(data)))
            other = write.predict(old, new)
            outputs = {
                **data.choices(),
                **confirm.read(json.dumps(confirm.compact(x, y, data))),
            }
            relabeled = {
                **other.choices(),
                **confirm.read(json.dumps(confirm.compact(old, new, other))),
            }
            self.assertEqual(data[:3], other[:3])
            for key, action in outputs.items():
                expected = tuple(map(table.__getitem__, write.construct(y, action)))
                self.assertEqual(expected, write.construct(new, relabeled[key]))
            self.assertTrue(
                set(outputs["stable"])
                <= set(outputs["one_check"])
                <= set(outputs["primary"])
            )
