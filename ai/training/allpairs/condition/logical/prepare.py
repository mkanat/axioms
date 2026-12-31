"""Reconstruct the four fixed Brown completions and hide their provenance."""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.allpairs.condition.run import (
    DATA,
    TMP,
    read,
    seal,
    training,
)
from ai.training.allpairs.condition.run import (
    HOME as ORIGINAL,
)
from ai.training.allpairs.condition.score import join

if TYPE_CHECKING:
    from collections.abc import Iterable

HERE = Path(__file__).parent
WORK = TMP / "logical"
METHODS = ("near", "one", "two", "full", "revision")
CONTROL = 245
READERS = 16


def digest(s: str) -> str:
    """Use stable orderings without relying on Python's process hash."""
    return sha256(s.encode()).hexdigest()


@dataclass(frozen=True)
class Question:
    """Use None for an automatically accepted exact completion."""

    doc: str
    answers: tuple[str | None, ...]
    change: str


def key(text: str) -> str:
    """Assign an opaque ID to a displayed sentence."""
    return digest("brown-read-v1/" + text)[:20]


def line(source: str, gap: int, word: str) -> str:
    """Supply one proposed word with identical surrounding text."""
    tokens = source.split()
    tokens[gap] = "[[" + word + "]]"
    return " ".join(tokens)


def add_controls(exact: dict[str, str], shown: dict[str, str]) -> set[str]:
    """Mix exact examples into the two panels for calibration."""
    controls = set(
        sorted(exact.keys() - shown.keys(), key=lambda k: digest("control/" + k))[
            :CONTROL
        ]
    )
    shown.update({k: exact[k] for k in controls})
    return controls


def data() -> tuple[list[Question], dict[str, str], set[str]]:
    """Validate the sealed run, join the word IDs and sample exact controls."""
    if seal(TMP / "test", "test") != (ORIGINAL / "test.sha256").read_text(
        encoding="utf-8"
    ):
        raise ValueError("Original predictions or inputs changed")
    words = {i: w for w, i in training("brown").items()}
    questions = []
    shown: dict[str, str] = {}
    exact: dict[str, str] = {}
    for row, case in zip(
        read(DATA / "brown/test.tsv"), join("brown", "test")["both"], strict=True
    ):
        _, _, gap, text = row.split("\t")
        r = case.prompt
        ids = (
            r.near,
            r.one or r.near,
            r.two or r.near,
            r.full or r.near,
            r.full if r.one else r.near,
        )
        answers = []
        for i in ids:
            display = line(text, int(gap), words[i])
            code = key(display)
            dest = exact if i == case.gold else shown
            if dest.setdefault(code, display) != display:
                raise ValueError("ID collision")
            answers.append(None if i == case.gold else code)
        change = (
            "new"
            if r.full and not r.one
            else "revision"
            if r.one and r.one != r.full
            else "same"
        )
        questions.append(Question(case.document, tuple(answers), change))
    controls = add_controls(exact, shown)
    if [sum(q.answers[i] is None for q in questions) for i in range(len(METHODS))] != [
        852,
        815,
        800,
        800,
        828,
    ]:
        raise ValueError("Exact benchmark changed")
    return questions, shown, controls


def panels(displays: dict[str, str]) -> dict[str, list[str]]:
    """Deal alternatives of each gap to different readers, shuffle each packet."""
    groups: dict[str, list[str]] = {}
    for k, text in displays.items():
        prefix, _, tail = text.partition("[[")
        gap = prefix + "[[...]]" + tail.partition("]]")[2]
        groups.setdefault(gap, []).append(k)
    packets: dict[str, list[str]] = {}
    for panel in "AB":
        ordered = sorted(groups, key=lambda gap: digest(panel + "/gap/" + gap))
        keys = [
            k
            for gap in ordered
            for k in sorted(groups[gap], key=lambda k: digest(panel + "/alt/" + k))
        ]
        if max(map(len, groups.values())) > READERS:
            raise ValueError("Too many alternatives")
        for n in range(READERS):
            name = f"{panel}{n:02}"
            packets[name] = sorted(
                keys[n::READERS], key=lambda k: digest(name + "/row/" + k)
            )
    return packets


def packet(keys: Iterable[str], displays: dict[str, str]) -> str:
    """Group rows by tens to make transcription checks local."""
    return "".join(
        f"{i // 10 + 1:03}.{i % 10} {displays[k]}\n" for i, k in enumerate(keys)
    )


def write(path: Path, text: str) -> None:
    """Require an existing record to agree on replay."""
    if path.exists() and path.read_text(encoding="utf-8") != text:
        raise ValueError(f"Changed {path}")
    path.write_text(text, encoding="utf-8")


def prepare() -> None:
    """Export only anonymous packets to scratch and checksums to the repository."""
    questions, displays, controls = data()
    (WORK / "display").mkdir(parents=True, exist_ok=True)
    (WORK / "votes").mkdir(exist_ok=True)
    hashes = []
    for name, keys in panels(displays).items():
        content = packet(keys, displays)
        write(WORK / "display" / name, content)
        hashes.append(f"{name}\t{len(keys)}\t{digest(content)}\n")
    write(HERE / "packets.tsv", "reader\tlines\tsha256\n" + "".join(hashes))
    print(len(questions), len(displays) - len(controls), len(controls), len(hashes))


if __name__ == "__main__":
    prepare()
