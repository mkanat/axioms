"""Generate continuations with the recurrence and introduction comparisons."""

from __future__ import annotations

import argparse
import csv
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.simple.write.new.invented import load
from ai.training.simple.write.prepare import PARTS, WORK
from ai.training.simple.write.run import digest, path

HERE = Path(__file__).parent
OUT = WORK / "recurrence"
FILES = ("answers", "labels", "words", "free.tsv")
type Text = tuple[str, ...]


class Prompt(NamedTuple):
    """One independent account and the prefix used to query a writer."""

    panel: str
    i: int
    source: Text
    prefix: Text
    ending: Text

    def request(self) -> str:
        """Delimit the supplied target prefix without writing its ending."""
        return " ".join(self.source) + "\t" + " ".join(self.prefix) + "\n"


def tokens(value: str) -> Text:
    """Use the canonical word boundaries."""
    return tuple(tokenize(value).casefold().split())


def invented() -> list[Prompt]:
    """Supply the first eight positions or stop just before a legitimate repeat."""
    prompts = []
    originals = load("original")
    for label in ("compact", "complete"):
        for i, t in load(label).items():
            if len(t) <= 8:
                raise ValueError("Missing independent ending")
            prompts.append(Prompt(label, i, originals[i], t[:8], t[8:]))
    with (HERE / "invented.tsv").open(encoding="utf-8") as f:
        for k, a, p, t in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            group = Prompt("repeat", int(k), tokens(a), tokens(p), tokens(t))
            pair = group.prefix[-1], group.ending[0]
            earlier = sum(
                group.prefix[j : j + 2] == pair for j in range(len(group.prefix) - 1)
            )
            supplied = sum(
                group.source[j : j + 2] == pair for j in range(len(group.source) - 1)
            )
            if not earlier or (group.i <= 6) != (supplied >= 2):
                raise ValueError(f"Missing intended self-displacement {k}")
            prompts.append(group)
    if len(prompts) != 44:
        raise ValueError("Incomplete invented panel")
    return prompts


def prompt_file(part: str) -> Path:
    """Keep the direct prompts separate from the gradual release of a whole article."""
    if part != "invented":
        return WORK / f"{part}.questions"
    file = OUT / "invented.prompts"
    file.write_text("".join(item.request() for item in invented()), encoding="utf-8")
    return file


def issue(parts: list[str]) -> None:
    """Process each partition with the same frozen observations."""
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        tmp = Path(folder)
        executable = tmp / "issue"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                HERE / "issue.cpp",
                "-o",
                executable,
            ],
            check=True,
        )
        source = WORK / "ordinary.pairs"
        prompts = {part: prompt_file(part) for part in parts}
        requests = [x for part, p in prompts.items() for x in (p, tmp / part)]
        subprocess.run([executable, source, *requests], check=True)
        for part, questions in prompts.items():
            prefix = OUT / part
            for kind in FILES:
                path(tmp / part, kind).replace(path(prefix, kind))
            with path(prefix, "sha256").open("w", encoding="utf-8") as f:
                for item in (source, questions, *(path(prefix, key) for key in FILES)):
                    print(digest(item), item, sep="  ", file=f)


def main() -> None:
    """Keep the invented material out of every calculation on independent articles."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", nargs="+", choices=(*PARTS, "invented"))
    args = parser.parse_args()
    issue(args.parts)


if __name__ == "__main__":
    main()
