"""Check signed comparisons and ballot assignments without corpus files."""

from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.completion.index import Index, build
from ai.training.movement.recheck.edges import choose, edge, observe
from ai.training.movement.recheck.find import Case, Training, candidates
from ai.training.movement.recheck.panels import ARMS, Used, fit
from ai.training.movement.recheck.read import Edit, chunks, read
from ai.training.movement.recheck.repeat_text import count


def check(actual: object, expected: object) -> None:
    """Fail when an observation differs, even with optimization enabled."""
    if actual != expected:
        raise AssertionError(f"Expected {expected}, got {actual}")


def fixture() -> tuple[Training, list[str], Case, Case]:
    """Allow two edits of the same occurrence. Only one has both clues."""
    data = Training(
        "ly",
        {"dog", "ran"},
        set(),
        {("dog", "ran"): {"slowly"}},
        {("ran", "home"): {"slowly", "proudly"}},
    )
    data.add(["dog", "ran", "home"])
    data.add(["the", "dog"])
    words = [
        "Before",
        ".",
        "The",
        "dog",
        "quickly",
        "ran",
        "home",
        ".",
        "After",
        ".",
    ]
    right, left = candidates(data, "book", 3, words)
    return data, words, right, left


def test_direction() -> None:
    """Changing signs swaps which outside word gains a new neighbor."""
    _, _, a, b = fixture()
    check(a.display().before, b.display().before)
    check(a.display().after, "The dog ran quickly home .")
    check(b.display().after, "The quickly dog ran home .")
    check(a.arms(), (True, True))
    check(b.arms(), (False, False))
    check(a.donors, 2)
    check(edge(a), ("quickly", "home"))
    check(edge(b), ("the", "quickly"))
    check(edge(b, "proudly"), ("the", "proudly"))
    check(Case.parse(a.line()), a)
    check(choose((a, b), {a: 2, b: 2}, {a: True, b: False}), (0, 0, 0.5))


def test_prior() -> None:
    """A known proposed pair vetoes the edit independently of its flanks."""
    data, words, right, left = fixture()
    data.add(["quickly", "ran"])
    check(list(candidates(data, "book", 3, words)), [right, left])
    data.add(["ran", "quickly"])
    check(list(candidates(data, "book", 3, words)), [left])
    data.add(["quickly", "dog"])
    check(list(candidates(data, "book", 3, words)), [])


def test_quartet() -> None:
    """One different form of evidence per book and four distinct sentences."""
    _, _, right, _ = fixture()
    cells = {
        k: [
            right._replace(
                book=str(i),
                shorter=int(k[0]),
                donors=2 * int(k[1]),
                sentence=(str(i), *right.sentence[1:]),
            )
        ]
        for i, k in enumerate(ARMS)
    }
    group = fit(cells, Used(set()))
    check(tuple(c.arms() for c in group), ARMS)
    check(fit(cells, Used(set(), {"1"})), ())
    check(fit(cells, Used({" ".join(group[2].sentence).casefold()})), ())


def test_packets() -> None:
    """One edit per mover in each packet. IDs do not affect the display digest."""
    items = [Edit(f"{i}@{j}", str(i), str(j)) for i in range(40) for j in range(4)]
    for label in ["a", "b"]:
        packets = chunks(items, label)
        check(sorted(e for group in packets.values() for e in group), sorted(items))
        for group in packets.values():
            check(len(group), len({e.before for e in group}))
    check(items[0].code(), items[0]._replace(key="old").code())
    with TemporaryDirectory() as temp:
        path = Path(temp) / "t"
        path.write_text("1\tx\ty\n2\tx\ty\n", encoding="utf-8")
        try:
            read(path)
        except ValueError:
            return
        raise AssertionError("Duplicate display was accepted")


def test_positions() -> None:
    """Separate paragraph boundaries, order, the first flank and the split."""
    rows = [
        ["the", "dog", "ran", "home"],
        ["home", "the", "quickly"],
        ["a", "dog", "ran", "home"],
    ]
    once, twice = observe(rows, {("home", "home"), ("the", "quickly"), ("dog", "home")})
    check(once, {("the", "quickly"): 1})
    check(twice, {("dog", "home"): 2})
    with TemporaryDirectory() as temp:
        path = Path(temp)
        text = path / "body"
        text.write_text("".join(" ".join(row) + "\n" for row in rows), encoding="utf-8")
        build(text, path / "index")
        index = Index(path / "index")
        cut = index.starts[2]
        check(count(index, cut, rows[0]), (1, 0))
        check(count(index, cut, rows[2]), (0, 1))
        check(count(index, cut, ["ran", "home"]), (1, 1))
        check(count(index, cut, ["home", "home"]), (0, 0))


if __name__ == "__main__":
    test_direction()
    test_prior()
    test_quartet()
    test_packets()
    test_positions()
