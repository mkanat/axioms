"""Audit the actual origin of a correct string, including ambiguous titles."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from ai.training.completion.evaluate import key
from ai.training.completion.index import ROOT
from ai.training.definitions.compare import first, fresh
from ai.training.definitions.run import HORIZON, Corpus, propose
from ai.training.definitions.study import OUT


def selected(path: Path, rows: set[int]) -> dict[int, str]:
    """Read only the requested rows of an aligned text file."""
    with path.open(encoding="utf-8") as stream:
        return {i: line.rstrip("\n") for i, line in enumerate(stream) if i in rows}


def audit(source: str) -> list[str]:
    """Find the observed title and row that actually won each correct proposal."""
    pairs = fresh(source)
    folder = ROOT / source
    book = Corpus(folder)
    records: list[tuple[str, str, str, str, int]] = []
    for a, b in pairs:
        for item, other in ((a, b), (b, a)):
            if not first(item, "combined"):
                continue
            result = propose(book, item["prompt"])
            best = max(result.rows, key=lambda r: r.ranks()["combined"])
            if best.answer != item["answer"]:
                raise ValueError("Changed result")
            records.append(
                (item["i"], item["prompt"], other["prompt"], best.answer, best.row)
            )
    wanted = {r[-1] for r in records}
    pages = selected(folder / "train.ids", wanted)
    titles = selected(folder / "train.titles", wanted)
    text = selected(folder / "train.txt", wanted)
    lines: list[str] = []
    for index, prompt, control, answer, row in records:
        lead = text[row].split()[:HORIZON]
        if book.table.encode(lead) != book.text(row):
            raise ValueError("Misaligned material")
        for condition, query in [("actual", prompt), ("crossed", control)]:
            display = "\t".join([query, answer, titles[row], " ".join(lead)])
            meta = (source, index, condition, str(row), pages[row])
            lines.append("\t".join([key(display), *meta, display]))
    return lines


def displays() -> None:
    """Keep blinded readings separate from the key and source IDs."""
    records = audit("structured") + audit("encyclopedia")
    questions = {line.split("\t")[0]: line.split("\t", 6)[-1] for line in records}
    if len(set(questions.values())) != len(
        {line.split("\t", 6)[-1] for line in records}
    ):
        raise ValueError("ID collision")
    (OUT / "origins.tsv").write_text("\n".join(records) + "\n", encoding="utf-8")
    (OUT / "read.tsv").write_text(
        "".join(f"{k}\t{d}\n" for k, d in sorted(questions.items())), encoding="utf-8"
    )
    print(len(questions), "distinct displays")


def score() -> None:
    """Read the two source judgments independent of the matching question."""
    ratings: dict[str, int] = {}
    with Path(__file__).with_name("ratings.tsv").open(encoding="utf-8") as stream:
        for line in stream:
            uid, one, two = line.rstrip().split("\t")
            ratings[uid] = min(int(one), int(two))
    totals: Counter[tuple[str, str, int]] = Counter()
    seen: set[str] = set()
    with (OUT / "origins.tsv").open(encoding="utf-8") as records:
        for record in records:
            uid, source, _, condition, _, _, display = record.rstrip("\n").split(
                "\t", 6
            )
            if uid != key(display):
                raise ValueError("Changed display")
            totals[(source, condition, ratings[uid])] += 1
            seen.add(uid)
    if ratings.keys() != seen:
        raise ValueError("Incomplete review")
    for name, count in sorted(totals.items()):
        print(*name, count)


if __name__ == "__main__":
    displays()
    score()
