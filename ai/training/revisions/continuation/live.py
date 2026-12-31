"""Continue a revised paragraph from its old version and its new beginning."""

from __future__ import annotations

import argparse
import subprocess
from bisect import bisect_right
from contextlib import ExitStack
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.revisions.continuation.prepare import ROOT, encode, lexicon
from ai.training.revisions.continuation.run import compile_cpp, train
from ai.training.revisions.continuation.tables import (
    ANSWER,
    MISSING,
    Receipt,
    Record,
    Text,
    numbers,
)

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.revisions.continuation.tables import Words

POSITIONS = Struct("<38I")


# Each training witness has a different final place name. The prompt's
# place name occurs in neither version of any training sentence.
ILLUSTRATIONS = {
    "insert": (
        "the road crosses the valley near",
        "the road crosses the upper",
        "valley near",
    ),
    "replace": (
        "the center is in ny near",
        "the center is in new",
        "york near",
    ),
    "twice": (
        "the river crosses the valley near",
        "the river now",
        "flows east and crosses the upper valley near",
    ),
}


def demo_data(root: Path, example: str = "insert") -> tuple[str, str]:
    """Train on three constructed pairs and return one new prompt."""
    old, opening, rest = ILLUSTRATIONS[example]
    rows = []
    for page, town in enumerate(("oak hill", "west field", "kingston"), 1):
        earlier = f"{old} {town} ."
        current = f"{opening} {rest} {town} ."
        rows.append(f"{page}\t0\t{page}\t{page}\t{earlier}\t{current}\n")
    encode(root, "train", rows)
    train(root, quiet=True)
    return old + " pine ridge .", opening


class Reader:
    """Query the archive on arbitrary positive Mass IDs. Use an ExitStack."""

    def __init__(self, stack: ExitStack, folder: Path) -> None:
        """Load the training archive in a persistent process."""
        process = stack.enter_context(
            subprocess.Popen(
                [compile_cpp(folder, "reader"), folder / "train"],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
            )
        )
        if process.stdin is None or process.stdout is None:
            raise RuntimeError("Reader pipes missing")
        self.input = process.stdin
        self.output = process.stdout
        self.methods = self.output.readline().decode("ascii").split()
        if len(self.methods) != 44:
            raise RuntimeError("Wrong reader signature")

    def ask(self, old: Words, opening: Words) -> Receipt:
        """Return the exact ballots used by the batch comparisons."""
        if not old or not opening:
            raise ValueError("Supply two nonempty strings")
        request = " ".join(map(str, (len(old), *old, *opening))) + "\n"
        self.input.write(request.encode("ascii"))
        self.input.flush()
        record = Record(*POSITIONS.unpack(self.output.read(POSITIONS.size)))
        buffer = self.output.read(len(self.methods) * ANSWER.size)
        responses: dict[str, Words] = dict(
            zip(self.methods, ANSWER.iter_unpack(buffer), strict=True)
        )
        return Receipt(record, responses)


class Inventory:
    """Hold known spellings and append newly supplied Masses."""

    def __init__(self, root: Path) -> None:
        """Use the training table only."""
        self.ids = lexicon(root / "train" / "words")
        self.names = list(self.ids)

    def tokens(self, text: str) -> Words:
        """Give the same Mass the same new ID on both sides."""
        result = []
        for w in tokenize(text).casefold().split():
            if w not in self.ids:
                self.ids[w] = len(self.names)
                self.names.append(w)
            result.append(self.ids[w])
        if not result:
            raise ValueError("Empty paragraph")
        return tuple(result)

    def show(self, ids: Sequence[int]) -> str:
        """Do not display padding as words."""
        return " ".join(self.names[i] for i in ids if i and i != MISSING)


class Draft(NamedTuple):
    """Each step receives only the earlier words of this same draft."""

    words: Words
    stop: str
    steps: list[Receipt]


def write(
    reader: Reader, old: Words, opening: Words, method: str, length: tuple[int, int]
) -> Draft:
    """Use the emitted text to choose another reply at each step."""
    stride, limit = length
    if stride not in {1, 6} or limit < 1:
        raise ValueError("Use a stride of one or six and a positive limit")
    steps = []
    chosen: Words = ()
    while len(chosen) < limit:
        receipt = reader.ask(old, opening + chosen)
        steps.append(receipt)
        for w in receipt.responses[method][: min(stride, limit - len(chosen))]:
            if w in {MISSING, 0}:
                return Draft(chosen, "End" if not w else "abstain", steps)
            chosen += (w,)
    return Draft(chosen, "limit", steps)


def inspect(root: Path, name: Inventory, draft: Draft, *, demo: bool) -> None:
    """Display the whole marked ballot and the training witness, if active."""
    train_text = Text(root / "train" / "current")
    train_old = Text(root / "train" / "old")
    next_old = numbers(root / "train" / "next")
    addresses = {
        bisect_right(train_text.starts, r.data.site) - 1
        for r in draft.steps
        if r.data.flags & 1
    }
    labels = {}
    if addresses and not demo:
        with (root / "train" / "labels").open(encoding="ascii") as f:
            for i, line in enumerate(f):
                if i in addresses:
                    labels[i] = line.split()[:2]
                    if len(labels) == len(addresses):
                        break
    for step, r in enumerate(draft.steps, 1):
        info = r.data
        print(
            f"  step {step}  old aligned through {info.anchor}, new gap {info.gap}, longest old ending {info.old_width}"
        )
        if not info.flags & 1:
            print("    no principal transfer")
            continue
        source = bisect_right(train_text.starts, info.site) - 1
        at = info.site + 1 - train_text.starts[source]
        cut = at - info.gap
        a = next_old[info.site] - train_old.starts[source]
        former = train_old.row(source)
        current = train_text.row(source)
        print(
            f"    {info.support} of {info.n1} votes, matched left {info.l1}, right {info.r1}"
        )
        print("    principal whole reply", name.show(r.responses["marked"]))
        if info.resume != MISSING:
            print(
                f"    write {info.before} literal positions, then resume at old offset {info.anchor + info.resume}"
            )
        else:
            print("    whole reply from donor")
        print(
            "    training old    ",
            name.show(former[max(0, a - 3) : a]),
            "|",
            name.show(former[a : a + 6]),
        )
        print(
            "    training current",
            name.show(current[max(0, cut - 3) : at]),
            "|",
            name.show(current[at : at + 6]),
        )
        if source in labels:
            page, revision = labels[source]
            print(f"    https://en.wikipedia.org/?curid={page}")
            print(f"    https://en.wikipedia.org/w/index.php?oldid={revision}")


def main() -> None:
    """Read the two supplied texts, then show continuations and optional witnesses."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--old", help="full older lead")
    p.add_argument("--prefix", help="visible beginning of the revised lead")
    p.add_argument("--stride", type=int, choices=(1, 6), default=6)
    p.add_argument("--limit", type=int, default=6)
    p.add_argument(
        "--rule",
        action="append",
        help="e.g. base, marked, marked_col, combined, combined_col",
    )
    p.add_argument(
        "--trace",
        action="store_true",
        help="trace the principal whole ballot along this draft",
    )
    source = p.add_mutually_exclusive_group()
    source.add_argument("--pilot", action="store_true")
    source.add_argument(
        "--demo", nargs="?", const="insert", choices=tuple(ILLUSTRATIONS)
    )
    args = p.parse_args()
    if not args.demo and not (args.old and args.prefix):
        p.error("Pass --old and --prefix or choose --demo")
    with ExitStack() as stack:
        root = ROOT / "pilot" if args.pilot else ROOT
        old_text, prompt_text = args.old, args.prefix
        if args.demo:
            root = Path(stack.enter_context(TemporaryDirectory()))
            earlier, opening = demo_data(root, args.demo)
            old_text, prompt_text = old_text or earlier, prompt_text or opening
        names = Inventory(root)
        old = names.tokens(old_text)
        prefix = names.tokens(prompt_text)
        reader = Reader(stack, root)
        print("old   ", names.show(old))
        for rule in args.rule or ["base", "marked"]:
            if rule not in reader.methods:
                p.error(f"Choose one of {', '.join(reader.methods)}")
            d = write(reader, old, prefix, rule, (args.stride, args.limit))
            print(f"{rule}  {names.show(prefix)} | {names.show(d.words)} [{d.stop}]")
            if args.trace:
                inspect(root, names, d, demo=bool(args.demo))


if __name__ == "__main__":
    main()
