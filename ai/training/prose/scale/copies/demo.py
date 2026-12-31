"""See which continuations can change when the writer sees only copies."""

from __future__ import annotations

import io
import shutil
import subprocess
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import build
from ai.training.prose import prepare
from ai.training.prose.free.questions import Prompt
from ai.training.prose.run import compile_program
from ai.training.prose.scale.copies.prepare import ARMS, FACTORS, duplicate
from ai.training.prose.scale.copies.run import (
    METHODS,
    Earliest,
    observation,
    reduced,
)
from ai.training.prose.scale.write.choices import Decisions

if TYPE_CHECKING:
    from ai.training.prose.scale.copies.run import Site

PROMPTS = (
    "a station at new keled was open . in the evening",
    "a terminal near lake rivul went dark . in the morning",
    "the quiet observatory opened",
    "eastern road ends in",
)


class Example(NamedTuple):
    """A rendered selection and its exact support in the training text."""

    info: Site
    replies: dict[str, str]


def material(source: Path) -> None:
    """Supply two similar first paragraphs in one article and five singletons."""
    articles = [
        [
            "the station at orzel was open . in the evening orzel was closed to visitors .",
            "the station at zelin was open . in the evening zelin was closed to visitors .",
            "the quiet observatory opened at sunset .",
            "eastern trail ends in forest .",
            *["more common material ."] * 1700,
        ],
        *[
            [
                f"the terminal near {w} went dark . in the morning {w} reopened for travelers ."
            ]
            for w in ("daran", "pella", "rondel", "elloma", "mikael")
        ],
    ]
    articles[1].extend(
        ("the small museum opened each morning .", "lower street ends in lakes .")
    )
    articles[2].extend(
        ("the old museum opened each morning .", "higher lane ends in lakes .")
    )
    articles[3].append("the nearby museum opened each morning .")
    path = source / "links"
    path.mkdir(parents=True)
    n = 0
    with (
        (path / "train.txt").open("w", encoding="ascii") as f,
        (path / "train.pages").open("w", encoding="ascii") as meta,
        (path / "train.ids").open("w", encoding="ascii") as ids,
    ):
        for i, rows in enumerate(articles, 1):
            print(i, 0, 0, i, n, n + len(rows), "-", "-", sep="\t", file=meta)
            for line in rows:
                print(line, file=f)
                print(i, file=ids)
            n += len(rows)
    with redirect_stdout(io.StringIO()):
        build(path / "train.txt", path / "index")
    prepare.build("train", path, source / "prose")


def compute(work: Path) -> dict[str, dict[str, Example]]:
    """Rebuild exact votes for each arm from independent small training files."""
    base = work / "once"
    material(base)
    for k in FACTORS:
        duplicate(base, work, k)
    programs = [compile_program("live/" + name, work) for name in ("inspect", "joint")]
    previous = compile_program("returns/previous", work)
    results = {p: dict[(str, Example)]() for p in PROMPTS}
    for label in ARMS:
        path = work / label
        (path / "prose/returns").mkdir()
        subprocess.run([previous, path], check=True, stdout=subprocess.DEVNULL)
        (path / "prose/live").mkdir()
        for binary in programs:
            shutil.copy2(binary, path / "prose/live" / binary.name)
        with Decisions(prepared=path) as r:
            earliest = Earliest(path)
            for i, prompt in enumerate(PROMPTS):
                q = Prompt((), r.names.encode(prompt))
                e = r.inspect(q.prefix)
                choices = {
                    m: (earliest.choose(e) if m == "earliest" else reduced(r, q, e, m))
                    for m in METHODS
                }
                results[prompt][label] = Example(
                    observation(i, e),
                    {m: r.names.show(d.reply) for m, d in choices.items()},
                )
    return results


def demo() -> None:
    """Show all controlled writing changes without reading the downloaded corpus."""
    with TemporaryDirectory() as tmp:
        cases = compute(Path(tmp))
    print("Same keeps each original article's number on every copy.")
    print("New counts each copy as a different article.")
    print("The number gives the total number of copies including the original.")
    for prompt, choices in cases.items():
        print(f"\nGiven  {prompt}")
        print(f"{'Draw':<7} {'Sites':>5}  {'Articles':>8}  {'Three':<36} Text")
        for label, row in choices.items():
            three = row.replies["three"] or "[abstain]"
            text = row.replies["text"] or "[abstain]"
            print(
                f"{label:<7} {row.info.sites:>5}  {row.info.pages:>8}  {three:<36} {text}"
            )


if __name__ == "__main__":
    demo()
