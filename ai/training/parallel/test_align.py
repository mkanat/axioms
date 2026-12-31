"""Exercise the continuation rules without downloading data."""

from __future__ import annotations

from fractions import Fraction
from itertools import permutations, product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from ai.training.parallel import run
from ai.training.parallel.align import complete, parse, replace, spell, tokenize, whole
from ai.training.parallel.run import Results


def _check(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"Expected {expected}, got {actual}")


def test_reuse() -> None:
    """A varying Collection can be longer than its counterpart."""
    history = [tokenize("The red barn resembles the red barn.")]
    _, _, choices = complete(history, tokenize("The small blue box resembles the"))
    _check(choices["order"], [tokenize("red barn.")])
    _check(choices["reuse"], [tokenize("small blue box.")])
    _, _, fresh = complete([("x", "says", "x"), ("y", "says", "y")], ("z",))
    _check(fresh["reuse"], [("says", "z")])
    _check(replace(("x",), {(("x",), ("y",)), (("x",), ("z",))}), ("x",))


def test_associations() -> None:
    """Check both possible requested positions under all renamings of six Masses."""
    for a, b, c, d, e, f in permutations("abcdef"):
        facts = [(a, "+", b, "-", c), (d, "+", e, "-", f)]
        for old, new in ((b, e), (c, f)):
            _, _, choices = complete([*facts, (a, "=", old, ".")], (d, "="))
            _check(choices["reuse"], [(old, ".")])
            _check(choices["pair"], [(new, ".")])


def test_collections() -> None:
    """Two different observed intervals can resolve one row's ambiguity."""
    parts = [xs for size in (1, 2, 3) for xs in product("ab", repeat=size)]
    unambiguous = baseline = combined = total = 0
    for x, y in product(parts, repeat=2):
        row = ("begin", *x, "bridge", *x, "end")
        other = ("begin", "c", "bridge", "c", "end")
        for n in range(len(y) + 1):
            prefix = ("begin", *y, "bridge", *y[:n])
            expected = [(*y[n:], "end")]
            single = whole([row], prefix, [])
            _check(single, whole([row, row], prefix, []))
            _check(whole([row, other], prefix, []), expected)
            pair = complete([row], prefix)[-1]["pair"]
            unambiguous += single == expected
            baseline += pair == expected
            combined += whole([row], prefix, pair) == expected
            total += 1
    _check((total, unambiguous, baseline, combined), (672, 574, 196, 606))


def test_letters() -> None:
    """Transfer changes across Masses, or reject inconsistent evidence."""
    history = [tokenize("fox gives foxes"), tokenize("box gives boxes")]
    prefix = tokenize("brush gives")
    _check(spell(history, prefix, []), [("brushes",)])
    _check(spell(history, prefix, [], rotate=True), [])
    _check(spell([history[0], history[0]], prefix, []), [])


def test_separation() -> None:
    """Brown boundaries and a recurring unfamiliar separator are independent."""
    with TemporaryDirectory() as directory:
        path = Path(directory) / "train.txt"
        path.write_text("x .\n" * 100, encoding="utf-8")
        _check(parse("A x. B x", path), ([tokenize("A x.")], tokenize("B x")))
        rows, prefix = parse("one prints one ◇ two prints two ◇ three prints", path)
        _check(complete(rows, prefix)[-1]["pair"], [("three", "◇")])


def test_prefix() -> None:
    """Reveal authentic earlier rows only inside their own document."""
    with TemporaryDirectory() as directory:
        base = Path(directory) / "brown"
        base.mkdir()
        (base / "test.txt").write_text(
            "b c d a e old\na b c d e new\na b c d e\n", encoding="utf-8"
        )
        (base / "test.ids").write_text("first\nfirst\nother\n", encoding="utf-8")
        with patch.object(run, "ROOT", Path(directory)):
            first, second, last = run.rows("brown", "test")
    _check(first[1], [])
    _check(second, ("first", [tokenize("b c d a e old")], tuple("abcde"), ("new",)))
    _check(last, ("other", [], tuple("abcde"), ()))
    signed, unordered, _ = complete(second[1], second[2])
    _check((signed, unordered), (1, 5))


def test_ties() -> None:
    """An explicit vote for End differs from absence of any evidence."""
    _, _, answers = complete([("x",), ("x", "y")], ("x",))
    _check(answers["pair"], [(), ("y",)])
    _, _, unknown = complete([("x",)], ("z",))
    _check(unknown["pair"], [])
    totals = Results()
    totals.add([], (), (), answers)
    totals.add([], (), (), unknown)
    _check(totals.credit["pair"]["full"], Fraction(1, 2))


if __name__ == "__main__":
    test_reuse()
    test_associations()
    test_collections()
    test_letters()
    test_separation()
    test_prefix()
    test_ties()
    print("All checks passed.")
