"""Compare the order of the words in the body with the order of the notices."""

from __future__ import annotations

from collections import Counter

from ai.training.corpus.pg19 import DEST
from ai.training.parallel.revision.errata.collect import MARKS, notes, read
from ai.training.parallel.revision.errata.open.letters import Inventory
from ai.training.parallel.revision.errata.open.streams import WORK, cuts, ids
from ai.training.parallel.revision.errata.open.writer import Writer, advance

PATH = WORK / "sequence.tsv"
NOTES = WORK / "notes.tsv"
PAIRS = WORK / "pairs.tsv"


def prepare() -> None:
    """Ask which direction occurs more often in each of the earlier books."""
    writer = Writer(Inventory({}), read("learn"))
    WORK.mkdir(parents=True, exist_ok=True)
    assessed = books = 0
    extra: set[str] = set()
    pairs = set(writer.evidence.seen)
    with PATH.open("w", encoding="utf-8") as out:
        for name in ids("learn"):
            lines = (DEST / "parts" / name).read_bytes().splitlines()
            for i in notes(lines):
                extra.update(x for x in lines[i].decode().split() if x.isalpha())
            events = list(cuts(lines))
            if not events:
                continue
            books += 1
            votes: Counter[int] = Counter()
            for cut, text in advance(lines, events, writer.lexicon):
                words = lines[cut.row].decode().split()[cut.stop : cut.stop + 2]
                if len(words) != 2 or words[1] not in MARKS or not words[0].isalpha():
                    continue
                if cut.word != words[0]:
                    pairs.add(frozenset((cut.word, words[0])))
                anchor = text.anchors.get((cut.bridge, cut.quote))
                if (
                    anchor is None
                    or writer.bridge(cut.bridge)[0] != 2
                    or text.counts[words[0]] != 1
                ):
                    continue
                pos = text.text.index(b" " + words[0].encode() + b" ")
                votes[(pos > anchor.at) - (pos < anchor.at)] += 1
            if votes:
                print(name, votes[-1], votes[0], votes[1], sep="\t", file=out)
                assessed += 1
    print("Books with queries", books, "and anchored pairs", assessed)
    NOTES.write_text("".join(w + "\n" for w in sorted(extra)), encoding="utf-8")
    PAIRS.write_text(
        "".join(a + "\t" + b + "\n" for a, b in sorted(map(sorted, pairs))),
        encoding="utf-8",
    )
    print("Alphabetic forms in excluded notes", len(extra), "known pairs", len(pairs))


def order(*, show: bool = False) -> int:
    """Take one vote per book, returning zero if the books tie."""
    steps: Counter[int] = Counter()
    documents: Counter[int] = Counter()
    with PATH.open(encoding="utf-8") as source:
        for line in source:
            a, b, c = map(int, line.split()[1:])
            steps.update({-1: a, 0: b, 1: c})
            documents[(c > a) - (c < a)] += 1
    if show:
        print(
            "Observed steps", sorted(steps.items()), "books", sorted(documents.items())
        )
    return (documents[1] > documents[-1]) - (documents[1] < documents[-1])


if __name__ == "__main__":
    prepare()
    order(show=True)
