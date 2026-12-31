"""Write a continuation from an arbitrary opening, with its training witnesses."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.recurrence.ledger import DATA, SOURCE, Vote, numbers, records
from ai.training.recurrence.openings import Vocab, eligible, read_frames
from ai.training.recurrence.policy import prefer, use
from ai.training.recurrence.suffix.write import predict
from ai.training.recurrence.survey import compile_program

if TYPE_CHECKING:
    from ai.training.recurrence.ledger import Record, Seq
    from ai.training.recurrence.openings import Frame


class Response(NamedTuple):
    """A complete proposal, the ordinary alternative and their contributing rows."""

    result: Seq
    ordinary: Record
    movement: Record | None


def request(
    v: Vocab, table: dict[Frame, int], lines: list[list[int]], file: Path
) -> int:
    """Emit requests only for complete supplied prefixes."""
    n = 0
    with file.open("w", encoding="utf-8") as out:
        for i, p in enumerate(lines):
            for q, options in eligible(v, table, p):
                if q != len(p):
                    continue
                args = [x for pair in options for x in pair]
                print(i, q, *p, len(options), *args, file=out)
                n += 1
    return n


def align(v: Vocab, lines: list[list[int]]) -> dict[int, Record]:
    """Use the same compiled writer and training tables as in evaluation."""
    with tempfile.TemporaryDirectory(dir=DATA) as tmp:
        path = Path(tmp)
        n = request(v, read_frames(DATA / "frames"), lines, path / "show.requests")
        if not n:
            return {}
        subprocess.run(
            [compile_program("write"), SOURCE / "index", DATA, path.name + "/show"],
            check=True,
        )
        result = {int(r["row"]): r for r in records(path / "show.tsv")}
        if n != len(result):
            raise ValueError("Missing replies")
        return result


def one(m: Record | None, s: Record) -> Response:
    """Prefer movement only when the training agreement justifies it."""
    plain = numbers(s["whole"])
    reply = plain
    if m is not None:
        vote = Vote(*numbers(m["move_vote"]))
        reply = prefer(vote, numbers(m["move"]), plain)
    return Response(reply, s, m)


def complete(v: Vocab, lines: list[list[int]]) -> list[Response]:
    """Return a six-token proposal per opening, or stop at End or an abstention."""
    moved = align(v, lines)
    return [one(moved.get(i), s) for i, s in enumerate(predict(lines))]


def text(v: Vocab, seq: Seq | list[int]) -> str:
    """Show folded output with explicit stopping decisions."""
    if not seq:
        return "[no answer]"
    return " ".join(v.words[w] or "[End]" for w in seq)


def explain(v: Vocab, p: list[int], response: Response) -> None:
    """Display the resolved positions and first supporting occurrence."""
    answer, s, m = response
    print("Prompt      ", text(v, p))
    print("Continuation", text(v, answer))
    print("Suffix      ", text(v, numbers(s["whole"])))
    print(s["width"], "final positions in", s["pages"], "training pages")
    if m is None:
        print("No recurring opening meets the conditions.")
        return
    w, b, c = int(m["w"]), int(m["b"]), int(m["c"])
    print("X          ", text(v, p[:w]))
    print("B and C    ", text(v, p[w : w + b]), "...", text(v, p[-c:]))
    print(
        m["repeats"],
        "returns in",
        m["sites"],
        "positions across",
        m["pages"],
        "training pages",
    )
    vote = Vote(*numbers(m["move_vote"]))
    print("Literal    ", text(v, numbers(m["literal"])))
    print("Move       ", text(v, numbers(m["move"])))
    print(vote.count, "votes", "(tie)" if vote.tied else "(untied)")
    if vote.step < 6:
        print("Return begins at", vote.step + 1, "among the six requested positions.")
    print("Used Move" if use(vote) else "Used Suffix")
    witness(v, vote)


def witness(v: Vocab, vote: Vote) -> None:
    """Recover the donor by reading only its visible start."""
    site = Struct("=4I")
    with (DATA / "sites").open("rb") as sites:
        sites.seek(site.size * vote.first)
        row, cut, width, step = map(int, site.unpack(sites.read(site.size)))
    pos = Struct("=I")
    with (SOURCE / "index" / "starts").open("rb") as rows:
        rows.seek(pos.size * row)
        start = int(pos.unpack(rows.read(pos.size))[0])
    with (SOURCE / "index" / "text").open("rb") as words:
        words.seek(pos.size * start)
        take = Struct(f"={cut}I")
        donor = list(map(int, take.unpack(words.read(take.size))))
    if step != vote.step:
        raise ValueError("Inconsistent witness")
    print(
        "First supporting training row",
        row,
        "at cut",
        cut,
        "with",
        text(v, donor[:width]),
    )


def show(inputs: list[str]) -> None:
    """Tokenize unmodified English and display all choices."""
    v = Vocab(SOURCE / "index")
    p = [v.encode(tokenize(s)) for s in inputs]
    if not all(p):
        raise ValueError("Please supply at least one visible symbol")
    for line, answer in zip(p, complete(v, p), strict=True):
        explain(v, line, answer)
        print()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompt", required=True, action="append")
    show(parser.parse_args().prompt)
