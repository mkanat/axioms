"""Choose one visible prompt per sampled page, with separate samples for broad and selected starts."""

from __future__ import annotations

import argparse
import hashlib
import subprocess
import tempfile
from collections import defaultdict
from pathlib import Path

from ai.training.corpus.encyclopedia import tokenize
from ai.training.recurrence.ledger import DATA, SOURCE, Vote, numbers, records
from ai.training.recurrence.openings import Vocab
from ai.training.recurrence.policy import use
from ai.training.recurrence.reopen.assess import loop
from ai.training.recurrence.reopen.chain import NAMES, OUT
from ai.training.recurrence.reopen.verify import trails
from ai.training.recurrence.survey import compile_program

SIZE = 2048


def select(split: str) -> dict[int, tuple[str, int]]:
    """Map a sampled row to its cut rank or to a selected gate cut."""
    ids = (SOURCE / f"{split}.ids").read_text(encoding="ascii").splitlines()

    def rank(row: int, name: str) -> int:
        key = f"reopen/{split}/{name}/{ids[row]}"
        return int.from_bytes(hashlib.sha256(key.encode("ascii")).digest())

    rows = sorted(range(len(ids)), key=lambda i: rank(i, "page"))
    chosen = {i: ("broad", rank(i, "cut")) for i in rows[:SIZE]}
    gates: dict[int, list[int]] = defaultdict(list)
    for entry in records(DATA / f"{split}.tsv"):
        r = int(entry["row"])
        if r not in chosen and use(Vote(*numbers(entry["move_vote"]))):
            gates[r].append(int(entry["cut"]))
    for row in sorted(gates, key=lambda i: rank(i, "gate-page"))[:SIZE]:
        chosen[row] = ("gate", gates[row][rank(row, "gate-cut") % len(gates[row])])
    if len(chosen) != SIZE * 2:
        raise ValueError("Too few pages")
    return chosen


def prompts(split: str) -> None:
    """Give unknown Masses new numbers from visible words only, with zero training counts."""
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=OUT) as temp:
        stage(split, Path(temp))
        for source in Path(temp).iterdir():
            source.replace(OUT / source.name)


def stage(split: str, destination: Path) -> None:
    """Publish each file only when complete, including on a repeated draw."""
    chosen = select(split)
    v = Vocab(SOURCE / "index")
    with (
        (SOURCE / f"{split}.txt").open(encoding="utf-8") as source,
        (destination / f"{split}.prompts").open("w", encoding="ascii") as prompts,
        (destination / f"{split}.sample").open("w", encoding="ascii") as sample,
    ):
        for row, raw in enumerate(source):
            if row in chosen:
                panel, j = chosen[row]
                words = raw.split()
                cut = j if panel == "gate" else 1 + (j % len(words))
                p = v.encode(" ".join(words[:cut]))
                if not p or len(p) != cut:
                    raise ValueError("Invalid cut")
                print(row, cut, *p, file=prompts)
                print(row, panel, file=sample)
    extra = v.words[v.first_new :]
    (destination / f"{split}.extra").write_bytes(bytes(x.isalpha() for x in extra))
    (destination / f"{split}.words").write_text(
        "".join(w + "\n" for w in extra), encoding="utf-8"
    )


def write(split: str) -> None:
    """Give the writer only the training observations, visible prompts and letter flags."""
    subprocess.run(
        [compile_program("reopen/roll"), SOURCE / "index", DATA, OUT / split],
        check=True,
    )


def show(inputs: list[str]) -> None:
    """Write up to 36 positions from arbitrary visible prompts."""
    v = Vocab(SOURCE / "index")
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        name = f"{Path(tmp).name}/sample"
        with (OUT / f"{name}.prompts").open("w", encoding="ascii") as out:
            for i, text in enumerate(inputs):
                p = v.encode(tokenize(text))
                if not p:
                    raise ValueError("Empty prompt")
                print(i, len(p), *p, file=out)
        (OUT / f"{name}.extra").write_bytes(
            bytes(w.isalpha() for w in v.words[v.first_new :])
        )
        write(name)
        for t in trails(name):
            if t.arm == 0:
                print("Prompt", inputs[t.row])
            ending = "[limit]"
            if not t.steps[-1].reply:
                ending = "[abstain]"
            elif not t.written[-1]:
                ending = "[End]"
            elif t.arm < 4 and (cycle := loop(t)):
                ending = f"[loop of {cycle[1]} tokens from position {cycle[0] + 1}]"
            print(NAMES[t.arm], *(v.words[x] for x in t.written if x), ending)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", nargs="?", choices=["dev", "test"])
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--prompt", action="append")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.prompt and not (args.split or args.write):
        show(args.prompt)
    elif args.split and not args.prompt and args.write:
        write(args.split)
    elif args.split and not args.prompt:
        prompts(args.split)
    else:
        parser.error("Specify a split or --prompt followed by text")
