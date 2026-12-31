"""Ask the frozen writer about invented subjects and two independent accounts."""

from __future__ import annotations

import argparse
import csv
import io
import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.simple.write.prepare import WORK
from ai.training.simple.write.run import DICTIONARY, compile_writer, digest, selection

HERE = Path(__file__).parent
OUT = WORK / "new"
METHODS = ("copy", "target", "base", "paired")
type Text = tuple[str, ...]


def load(name: str) -> dict[int, Text]:
    """Use identical preprocessing on all inputs."""
    data = {}
    with (HERE / f"{name}.tsv").open(encoding="utf-8") as f:
        for key, text in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            data[int(key)] = tuple(tokenize(text).casefold().split())
    if list(data) != list(range(1, 17)):
        raise ValueError("Missing invented articles")
    return data


class Prompt(NamedTuple):
    """Details except the source and prefix stay outside generation."""

    page: int
    author: str
    task: str
    source: Text
    prefix: Text
    goal: Text
    source_first: str

    def request(self) -> str:
        """Exclude the intended completion and the source of the prompt."""
        return " ".join(self.source) + "\t" + " ".join(self.prefix) + "\n"


def prompts() -> list[Prompt]:
    """Use the first number in the detailed version as a preselected probe."""
    with (HERE / "before.sha256").open(encoding="utf-8") as f:
        for line in f:
            h, p = line.rstrip("\n").split("  ")
            if digest(HERE / p) != h:
                raise ValueError(f"Changed input {p}")
    source = load("original")
    questions = []
    for author in ("compact", "complete"):
        for i, text in load(author).items():
            a = source[i]
            wanted = [w for w in a if w.isdecimal()]
            x, y = wanted
            for n in (0, 8):
                if n <= len(text):
                    questions.append(
                        Prompt(i, author, str(n), a, text[:n], text[n:], x)
                    )
            if author == "complete":
                values = [w for w in text if w.isdecimal()]
                if sorted(values) != sorted(wanted) or x == y:
                    raise ValueError("Number correspondence changed")
                n = text.index(values[0])
                swap = {x: y, y: x}
                changed = tuple(swap.get(w, w) for w in a)
                questions.extend(
                    (
                        Prompt(i, author, "value", a, text[:n], text[n:], x),
                        Prompt(i, author, "swap", changed, text[:n], (values[1],), x),
                    )
                )
    return questions


class Reply(NamedTuple):
    """The stop is a separate decision."""

    words: Text
    stop: str

    def first(self) -> str:
        """Mark a stop if there is no next word."""
        return self.words[0] if self.words else f"[{self.stop}]"

    def match(self, text: Text) -> int:
        """Count continuous agreement from the opening."""
        n = 0
        while n < min(len(text), len(self.words)) and text[n] == self.words[n]:
            n += 1
        return n


type Key = tuple[int, str, str, str]


def generate(questions: list[Prompt]) -> dict[Key, Reply]:
    """Load the unmodified primary writer and run the full sheet in one batch."""
    OUT.mkdir(parents=True, exist_ok=True)
    text = "".join(q.request() for q in questions)
    command = [
        compile_writer(),
        WORK / "ordinary.pairs",
        DICTIONARY,
        *selection(),
        "live",
    ]
    result = subprocess.run(
        command, input=text, text=True, stdout=subprocess.PIPE, check=True
    )
    (OUT / "prompts.tsv").write_text(text, encoding="utf-8")
    (OUT / "free.tsv").write_text(result.stdout, encoding="utf-8")
    output = {}
    for r in csv.DictReader(
        io.StringIO(result.stdout), delimiter="\t", quoting=csv.QUOTE_NONE
    ):
        q = questions[int(r["page"])]
        if int(r["cut"]) != len(q.prefix):
            raise ValueError("Wrong prompt order")
        output[(q.page, q.author, q.task, r["method"])] = Reply(
            tuple(r["words"].split()), r["stop"]
        )
    if len(output) != len(questions) * len(METHODS):
        raise ValueError("Incomplete sheet")
    for i in range(1, 17):
        for m in METHODS:
            if output[(i, "compact", "0", m)] != output[(i, "complete", "0", m)]:
                raise ValueError("Changed response at Start")
    return output


def score(questions: list[Prompt], replies: dict[Key, Reply]) -> None:
    """Retain every answer in scratch and all per-case outcomes in the published sheet."""
    fields = ("n", "positions", "six", "through", "both", "both_first", "both_other")
    totals: defaultdict[tuple[str, str, str], Counter[str]] = defaultdict(Counter)
    with (OUT / "observations.tsv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(
            (
                "page",
                "author",
                "task",
                "source_first",
                "method",
                "goal",
                "first",
                "match",
                "length",
                "stop",
                "through",
                "both",
            )
        )
        for q in questions:
            for m in METHODS:
                answer = replies[(q.page, q.author, q.task, m)]
                h = answer.match(q.goal)
                numeric = q.task in {"value", "swap"}
                same = q.goal[0] == q.source_first
                full = h >= 36 or (
                    h == len(q.goal) == len(answer.words) and answer.stop == "end"
                )
                both = (
                    q.task == "value"
                    and h >= 1
                    and replies[(q.page, q.author, "swap", m)].first()
                    == next(w for w in q.source if w.isdecimal() and w != q.goal[0])
                )
                writer.writerow(
                    (
                        q.page,
                        q.author,
                        q.task,
                        q.source_first if numeric else "",
                        m,
                        q.goal[0] if numeric else "",
                        answer.first() if numeric else "",
                        h if not numeric else min(1, h),
                        len(answer.words),
                        answer.stop,
                        "" if numeric else int(full),
                        int(both) if q.task == "value" else "",
                    )
                )
                t = totals[(q.author, q.task, m)]
                t["n"] += 1
                t["positions"] += h if not numeric else min(1, h)
                t["six"] += not numeric and h >= 6
                t["through"] += not numeric and full
                t["both"] += both
                t["both_first"] += both and same
                t["both_other"] += both and not same
    with (OUT / "summary.tsv").open("w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow(("author", "task", "method", *fields))
        for k, tally in sorted(totals.items()):
            out.writerow((*k, *(tally[name] for name in fields)))


def main() -> None:
    """Optionally display every response to one invented article."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--page", type=int, choices=range(1, 17))
    args = parser.parse_args()
    todo = prompts()
    output = generate(todo)
    score(todo, output)
    if args.page:
        for q in todo:
            if q.page == args.page:
                print(q.author, q.task, " ".join(q.prefix))
                print("expected", " ".join(q.goal))
                for m in METHODS:
                    r = output[(q.page, q.author, q.task, m)]
                    print(m, " ".join(r.words), r.stop)
    print(OUT / "summary.tsv")


if __name__ == "__main__":
    main()
