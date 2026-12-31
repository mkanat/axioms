"""Continue a tokenized prefix and identify witnesses for every choice."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import ROOT
from ai.training.passages.scale.prepare import END, paragraphs
from ai.training.passages.scale.steps.run import WIDTH, training, visible
from ai.training.passages.scale.steps.width import Extended, Local, cycle

if TYPE_CHECKING:
    from ai.training.completion.index import Index
    from ai.training.passages.scale.steps.width import State

type History = dict[int, list[str]]


def replay(root: Path, split: str, target: int) -> tuple[History, list[str]]:
    """Recover a fixed prompt and its incomplete earlier paragraphs."""
    history: History = {}
    current = ""
    for row in paragraphs(root, split):
        if current != row.doc:
            current = row.doc
            history = {}
        if row.i == target and row.cut is not None:
            return history, row.words[: row.cut]
        if row.i > target:
            break
        history[row.i] = visible(row)
    raise ValueError("Choose an eligible open cut from the requested split")


def witnesses(index: Index, history: History, state: State, output: str) -> str:
    """Find observed rows at the winning length. Show one training example."""
    for width in range(len(state), 0, -1):
        origins = list(state[-width:])
        phrase = [*origins, output]
        prior = [
            row
            for row, words in history.items()
            if any(
                w == output and words[j - width : j + 1] == phrase
                for j, w in enumerate(words)
                if j >= width
            )
        ]
        request = " ".join(origins)
        if len(prior) == 1:
            return f"after '{request}', document row {prior[0]}"
        if prior:
            examples = ", ".join(map(str, prior[:4]))
            if len(prior) > 4:
                examples += f" and {len(prior) - 4} more"
            return f"after '{request}', document rows {examples}"
        positions = index.witnesses(index.encode(origins), width)
        if positions:
            code = 0 if output == END else index.ids[output]
            pos = next(p for p in positions if index.text[p + 1] == code)
            return f"after '{request}', training row {index.row(pos)}"
    raise ValueError("Choice lacked a supporting row")


def complete(
    root: Path, history: History, prefix: list[str], width: int, limit: int
) -> None:
    """Show a training-only and a document continuation when history exists."""
    if not prefix:
        raise ValueError("The prefix needs at least one token")
    local = Local()
    for words in history.values():
        local.add(words)
    print("Visible ending", *prefix[-10:])
    with training(root) as source:
        data = Extended(source)
        for active in [None, local] if history else [None]:
            print("Document" if active else "Training")
            output: list[str] = []
            for _ in range(limit):
                state = tuple((prefix[-width:] + output)[-width:])
                options = data.options(state, active)
                if not options:
                    print("  No witness")
                    break
                word = options[0]
                where = witnesses(source.index, history if active else {}, state, word)
                noun = "choice" if len(options) == 1 else "choices"
                print(f"  {word} ({where}, {len(options)} top {noun})")
                output.append(word)
                if word == END:
                    break
            print("Continuation", *output)
            position, repeat = cycle(prefix[-width:], output, width)
            if repeat:
                print("Repeated origins after", position, "moves. Cycle", *repeat)


def main() -> None:
    """Read whitespace-tokenized text or reuse a numbered evaluation cut."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["wiki", "pg19"])
    parser.add_argument("prefix", nargs="?")
    parser.add_argument("--history", type=Path, help="One tokenized paragraph per line")
    parser.add_argument(
        "--row", type=int, help="Replay the original masked histories and prefix"
    )
    parser.add_argument("--split", choices=["dev", "test"], default="test")
    parser.add_argument("--origins", type=int, choices=[2, 3], default=2)
    parser.add_argument("--limit", type=int, default=WIDTH)
    args = parser.parse_args()
    root = ROOT / args.corpus
    if args.row is not None:
        if args.prefix or args.history:
            parser.error("A row already supplies both the history and prefix")
        earlier, prefix = replay(root, args.split, args.row)
    else:
        if not args.prefix:
            parser.error("Supply a quoted prefix or --row")
        prefix = str(args.prefix).casefold().split()
        earlier: History = {}
        if args.history:
            with Path(args.history).open(encoding="utf-8") as file:
                for i, line in enumerate(file):
                    earlier[i] = [*line.casefold().split(), END]
    complete(root, earlier, prefix, args.origins, args.limit)


if __name__ == "__main__":
    main()
