"""Project training pair counts to the requested vocabulary, in bounded batches."""

from __future__ import annotations

import json
import subprocess
from typing import NamedTuple

from ai.training.allpairs.use_replication.panel import TEMP
from ai.training.completion.index import Index
from ai.training.homographs.evidence import COMMON
from ai.training.homographs.panel import ROOT

LIMIT = 13000


class Case(NamedTuple):
    """One spelling and four excerpts, two per sense."""

    word: str
    kind: str
    split: str
    shared: bool
    windows: list[list[int]]

    def cues(self, index: Index) -> list[frozenset[int]]:
        """Use the same global frequency boundary as before."""
        return [
            frozenset(
                x
                for x in row
                if x > 0
                and index.frequency(x) <= COMMON
                and index.words[x].isalpha()
                and index.words[x] != self.word
            )
            for row in self.windows
        ]


def cases() -> list[Case]:
    """Read the evaluation sample in the frozen order."""
    return [
        Case(*json.loads(line))
        for line in (TEMP / "cases.jsonl").read_text(encoding="utf-8").splitlines()
    ]


def main() -> None:
    """Save sparse projections without sense assignments or context membership."""
    index = Index(ROOT / "index")
    mask = bytes(
        w.isalpha() and index.frequency(i) <= COMMON for i, w in enumerate(index.words)
    )
    (TEMP / "mask").write_bytes(mask)
    batches: list[list[str]] = [[]]
    vocab: set[int] = set()
    frequencies = []
    with (TEMP / "queries").open("w", encoding="utf-8") as out:
        for case in cases():
            focus = index.ids.get(case.word, 0)
            cues: set[int] = set().union(*case.cues(index))
            frequencies.append(index.frequency(focus))
            if len(vocab) + len(cues) > LIMIT:
                vocab.clear()
                batches.append([])
            vocab.update(cues)
            line = " ".join(map(str, sorted(cues)))
            batches[-1].append(line)
            print(focus, line, file=out)
    print(
        "batches",
        list(map(len, batches)),
        "occurrences",
        sum(frequencies),
        max(frequencies),
        flush=True,
    )
    with (TEMP / "pairs").open("w", encoding="utf-8") as output:
        for i, batch in enumerate(batches):
            subprocess.run(
                [TEMP / "scan", ROOT / "index" / "text"],
                text=True,
                input="\n".join(batch) + "\n",
                stdout=output,
                check=True,
            )
            print("finished", i + 1, flush=True)


if __name__ == "__main__":
    main()
