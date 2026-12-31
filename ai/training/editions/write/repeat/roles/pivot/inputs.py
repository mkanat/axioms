"""Create independently requested variants of the authored instructions."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.write.repeat.cases import Prompt, split_words
from ai.training.editions.write.repeat.roles.verify import OUTPUT
from ai.training.editions.write.repeat.verify import issues

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.write.run import Seq

HERE = Path(__file__).parent
DATA = OUTPUT / "pivot"
AUTHORS = ("spring", "wood", "glass", "dawn", "ridge", "wave")


class Block(NamedTuple):
    """One independent instruction with a changed word, check and insertion."""

    key: str
    x: Seq
    one: str
    two: str
    check: str
    extra: Seq
    inflected: str

    @classmethod
    def parse(cls, s: str) -> Block:
        """Keep the later verb inflection outside the modern instructions."""
        code, sentence, p, q, r, more, v = s.split("\t")
        return cls(code, split_words(sentence), p, q, r, split_words(more), v)

    def offset(self) -> int:
        """Return the distance between the change and the repeat."""
        return 4 + (int(self.key[-2:]) - 1) // 4

    def pivot(self) -> int:
        """Locate the one word before the insertion."""
        return self.x.index("you", 1) - self.offset()

    def check_subject(self) -> bool:
        """Identify which role the third wording retains."""
        return int(self.key[-2:]) % 2 != 0

    def prompts(self) -> Iterator[Prompt]:
        """First the short forms, then all three with four inserted positions."""
        j, i = self.x.index("you", 1), self.pivot()
        for size, insert in (("s", ()), ("l", self.extra)):
            for name, form, subject in (
                ("a", self.one, True),
                ("b", self.two, False),
                ("c", self.check, self.check_subject()),
            ):
                src = (
                    *self.x[:i],
                    form,
                    *self.x[i + 1 : j - 1],
                    *insert,
                    *self.x[j - 1 :],
                )
                k = j + len(insert)
                single = (
                    "thou",
                    *src[1:k],
                    "thou" if subject else "thee",
                    self.inflected if subject else src[k + 1],
                    *src[k + 2 :],
                )
                several = ("ye", *src[1:k], "ye" if subject else "you", *src[k + 1 :])
                yield Prompt(
                    self.key + size + name,
                    "subject" if subject else "object",
                    src,
                    single,
                    several,
                )


def blocks(author: str) -> Iterator[Block]:
    """Only this directory supplies the new instructions."""
    file = HERE / "prompts" / f"{author}.tsv"
    rows = file.read_text(encoding="utf-8").splitlines()
    if len(rows) != 12 or any(len(s.split("\t")) != 7 for s in rows):
        raise ValueError("Require twelve lines with seven tab-separated fields each")
    for n, s in enumerate(rows, 1):
        b = Block.parse(s)
        if b.key != f"{author}{n:02}":
            raise ValueError(f"Incorrect key at line {n}")
        yield b


def verify(author: str) -> None:
    """Check counts and spacing before the independent readings."""
    rows = list(blocks(author))
    errors = []
    verbs = set()
    other = set()
    for n, b in enumerate(rows):
        x = b.x
        if x[:1] != ("you",) or x.count("you") != 2:
            errors.append(f"{b.key} Needs first You and second you")
            continue
        i, j = b.pivot(), x.index("you", 1)
        if i <= 1 or j + 1 >= len(x) or b.one != x[i]:
            errors.append(f"{b.key} Check word P at distance {b.offset()}")
            continue
        if len({b.one, b.two, b.check}) != 3 or len(b.extra) != 4:
            errors.append(
                f"{b.key} Need three different words plus four additional words"
            )
        if not all(
            w.isalpha() and w == w.casefold()
            for w in (b.two, b.check, b.inflected, *x[i:j], *b.extra)
        ):
            errors.append(f"{b.key} Check lower-case words and punctuation")
        allowed = {"the"} if n % 4 in {0, 1} else {"my", "our", "these", "those"}
        if x[i + 1] not in allowed:
            errors.append(f"{b.key} Check the next word after P")
        other.add(x[i + 1])
        if x[j - 1] != ("before", "after", "after", "before")[n % 4]:
            errors.append(f"{b.key} Check before or after")
        if x[j + 1] in verbs:
            errors.append(f"{b.key} Repeated verb")
        verbs.add(x[j + 1])
        for t in b.prompts():
            errors.extend(f"{t.key} {s}" for s in issues(t))
    diversity(rows, other, errors)
    if errors:
        raise SystemExit("\n".join(errors))
    print(author, "verified")


def diversity(rows: list[Block], other: set[str], errors: list[str]) -> None:
    """Require the stipulated variation within each author."""
    if (
        len({b.one for b in rows}) < 3
        or len({b.two for b in rows}) < 2
        or len({(b.one, b.two) for b in rows}) < 6
    ):
        errors.append("Use at least three different P, two Q and six combinations")
    if len(other - {"the"}) < 3:
        errors.append("Need at least three forms other than the")


def all_blocks() -> Iterator[Block]:
    """Retain the order of the issued records."""
    for author in AUTHORS:
        yield from blocks(author)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("author", choices=AUTHORS)
    verify(parser.parse_args().author)
