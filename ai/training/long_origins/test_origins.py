"""Small controlled alignments with known training document boundaries."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.completion.index import END, Index, build
from ai.training.completion.positions import next_mass
from ai.training.long_origins.audit import present
from ai.training.long_origins.origins import controls, predict
from ai.training.long_origins.study import OUT

if TYPE_CHECKING:
    from ai.training.long_origins.origins import Decision

NEAR = "a b c"
PROMPT = f"past red gold hole {NEAR}"


class TestOrigins(unittest.TestCase):
    """Unrelated witnesses, repetitions and genuine Collections."""

    def example(
        self, *rows: str, ends: list[int] | None = None
    ) -> tuple[Index, dict[str, Decision]]:
        """Three local witnesses win unless two other documents jointly align."""
        OUT.mkdir(parents=True, exist_ok=True)
        temp = tempfile.TemporaryDirectory(dir=OUT)
        self.addCleanup(temp.cleanup)
        folder = Path(temp.name)
        source = folder / "train"
        data = [*(f"{NEAR} local" for _ in range(3)), *rows]
        source.write_text("\n".join(data), encoding="utf-8")
        build(source, folder / "index")
        table = Index(folder / "index")
        prefix = table.encode(PROMPT.split())
        guesses = predict(table, ends or list(range(1, len(data) + 1)), prefix)
        self.assertEqual(guesses["nearest"].word, next_mass(table, prefix)["nearest"])
        self.assertEqual(guesses["nearest"].word, table.ids["local"])
        return table, guesses

    def test_veto(self) -> None:
        """One attested longer use suffices to retain the local choice."""
        row = f"hole {NEAR} far"
        table, choices = self.example(row, row, f"hole {NEAR} local")
        self.assertEqual(choices["run"].word, table.ids["far"])
        self.assertEqual(choices["veto"], choices["nearest"])

        _, missing = self.example(row, row)
        self.assertEqual(missing["veto"], missing["run"])
        self.assertEqual(missing["veto"].extra, (4,))
        self.assertEqual(missing["block"], missing["nearest"])
        self.assertEqual(missing["reverse"], missing["nearest"])
        self.assertEqual(missing["rotate"], missing["nearest"])

    def test_controls(self) -> None:
        """Both order changes preserve the same inventory and local anchor."""
        prefix = list(range(1, 13))
        for changed in controls(prefix).values():
            self.assertEqual(prefix[-3:], changed[-3:])
            self.assertEqual(prefix, sorted(changed))
            self.assertNotEqual(prefix, changed)

    def test_repetition(self) -> None:
        """Repeated witnesses in one paragraph cast only one vote per Mass."""
        row = f"hole {NEAR} far"
        table, choices = self.example(
            f"{row} {row} {row}", row, *[f"hole {NEAR} majority"] * 3
        )
        self.assertEqual(choices["veto"].word, table.ids["majority"])

    def test_gap(self) -> None:
        """The same separated Collection can be attested by different rows."""
        table, guesses = self.example(
            f"red gold south {NEAR} far", f"red gold north {NEAR} far"
        )
        self.assertEqual(guesses["run"], guesses["nearest"])
        self.assertEqual(guesses["pair"].word, table.ids["far"])
        self.assertEqual(guesses["pair"].extra, (5, 6))
        self.assertEqual(guesses["pair"].rows, (3, 4))
        self.assertEqual(guesses["pair"], guesses["skip"])

    def test_single(self) -> None:
        """An isolated distant match cannot start another pair."""
        table, guesses = self.example(f"gold one {NEAR} far", f"gold two {NEAR} far")
        self.assertEqual(guesses["pair"], guesses["nearest"])
        self.assertEqual(guesses["skip"].word, table.ids["far"])
        self.assertEqual(guesses["skip"].extra, (5,))

    def test_joint(self) -> None:
        """Extending to the left keeps all previously accepted positions."""
        table, guesses = self.example(
            f"hole {NEAR} close",
            f"hole {NEAR} close",
            f"red gold one {NEAR} far",
            f"red gold two {NEAR} far",
        )
        for method in ("run", "pair", "skip"):
            self.assertEqual(guesses[method].word, table.ids["close"])
            self.assertEqual(guesses[method].extra, (4,))

    def test_independent(self) -> None:
        """Corroboration requires distinct documents and the same origin."""
        _, guesses = self.example(
            f"hole {NEAR} far", f"hole {NEAR} far", ends=[1, 2, 3, 5]
        )
        self.assertEqual(guesses["run"], guesses["nearest"])
        _, split = self.example(f"hole {NEAR} far", f"gold one {NEAR} far")
        self.assertEqual(split["skip"], split["nearest"])

    def test_presence(self) -> None:
        """The full-index audit also distinguishes row endings from words."""
        table, _ = self.example(f"hole {NEAR}", f"gold {NEAR} far")
        short = table.encode(f"hole {NEAR}".split())
        long = table.encode(f"gold {NEAR}".split())
        self.assertTrue(present(table, short, END))
        self.assertFalse(present(table, long, END))
        self.assertFalse(present(table, short, table.ids["far"]))
        self.assertTrue(present(table, long, table.ids["far"]))

    def test_boundary(self) -> None:
        """Never bridge row boundaries to claim a previous origin."""
        table, guesses = self.example("gold", f"{NEAR} far", "gold", f"{NEAR} far")
        self.assertEqual(guesses["skip"], guesses["nearest"])
        self.assertEqual(predict(table, [7], table.encode(["unknown"])), {})


if __name__ == "__main__":
    unittest.main()
