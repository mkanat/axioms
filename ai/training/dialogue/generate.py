"""Write fresh completions or save complete runs before opening the reference file."""

from __future__ import annotations

import argparse
import hashlib
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import tokenize
from ai.training.dialogue.pairs import BASE

if TYPE_CHECKING:
    from collections.abc import Iterator

SHORT = (
    "local",
    "other",
    "copy",
    "front",
    "echo",
    "add",
    "both",
    "full",
    "wrong-add",
    "wrong",
    "reverse",
    "transpose",
    "raw",
    "switch",
    "untested",
    "corroborated",
    "wrong-corroborated",
)
LINKS = ("echo", "add", "switch")
CONTROL = ("local", "add", "both", "full", "corroborated")
LONG = ("ordinary", "narrow", "wide", "forced", "old", "literal", "displaced")
GOALS = ("target", "repeated", "wrong-target")
SPLICES = ("splice", "checked")
FIRST = 2 + len(SHORT) + len(LINKS)
EXTRA = len(GOALS) + len(LONG) + 2 * len(SPLICES)
ENGINE = BASE / "respond"
SOURCE = Path(__file__).with_name("respond.cpp")


def compile_engine() -> None:
    """Build the writer with a standard C++20 compiler."""
    subprocess.run(
        [
            "c++",
            "-std=c++20",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Wpedantic",
            str(SOURCE),
            "-o",
            str(ENGINE),
        ],
        check=True,
    )


def writer(name: str = "train", mode: str = "run") -> list[str]:
    """Supply training files alone as paths to the writer."""
    extra = "train" if name == "shifted" else name
    return [
        str(ENGINE),
        str(BASE / f"{name}.pairs"),
        str(BASE / f"{extra}.other"),
        mode,
    ]


def save(split: str, name: str) -> None:
    """Restrict speaker sensitivity runs to prompts with a withheld respondent."""
    suffix = "withheld" if name in {"omit", "matched"} else "prompts"
    tag = "run" if name == "train" else name
    mode = "run" if name == "train" else "control"
    output = BASE / f"{split}.{tag}"
    with (
        (BASE / f"{split}.{suffix}").open("rb") as prompts,
        output.open("wb") as answers,
    ):
        subprocess.run(writer(name, mode), stdin=prompts, stdout=answers, check=True)
    with output.open("rb") as completed:
        print(hashlib.file_digest(completed, "sha256").hexdigest(), output, flush=True)


def rows(split: str, tag: str = "run") -> Iterator[list[str]]:
    """Read tabular predictions and verify the expected number of fields."""
    with (BASE / f"{split}.{tag}").open(encoding="utf-8") as stream:
        for line in stream:
            fields = line.rstrip("\n").split("\t")
            expected = 2 + len(CONTROL)
            if tag == "run":
                expected = FIRST + (EXTRA if int(fields[1]) in {0, 8} else 0)
            if len(fields) != expected:
                raise ValueError(f"Bad {tag} output row {fields[:2]}")
            yield fields


def unpack(fields: list[str]) -> dict[str, str]:
    """Read the chosen goals, donor rows and their resulting strings."""
    names = [*GOALS, *LONG]
    for method in SPLICES:
        names.extend((method + "-source", method))
    return dict(zip(names, fields[FIRST:], strict=True))


def display(question: str, response: str) -> None:
    """Tokenize one live prompt in the same convention used for the corpus."""
    q = tokenize(question).casefold()
    r = tokenize(response).casefold()
    if not q:
        raise ValueError("Provide a nonempty question")
    prompt = f"0\t{len(r.split())}\t{q}\t{r}\t{q}\n"
    result = subprocess.run(
        writer(mode="write"),
        input=prompt,
        capture_output=True,
        encoding="utf-8",
        check=True,
    )
    fields = result.stdout.rstrip("\n").split("\t")
    print("question", q, sep="\t")
    print("prefix", r, sep="\t")
    print("corroborated", fields[2 + SHORT.index("corroborated")], sep="\t")
    for key, value in unpack(fields).items():
        if key not in {"displaced", "wrong-target"}:
            print(key, value, sep="\t")
    print("Generated continuations can contain unsupported claims.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    task = parser.add_mutually_exclusive_group(required=True)
    task.add_argument("--question")
    task.add_argument("--split", choices=("dev", "test"))
    parser.add_argument("--response", default="")
    options = parser.parse_args()
    compile_engine()
    if options.split:
        for source in ("train", "shifted", "omit", "matched"):
            save(options.split, source)
    else:
        display(options.question, options.response)
