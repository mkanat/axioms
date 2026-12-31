"""Order supplied words, optionally inferring one more from an English paragraph."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.descriptions.order.delete.write import (
    METHODS,
    compile_proposer,
    propose,
    read,
)
from ai.training.descriptions.order.prepare import MAXIMUM, WORK, observed
from ai.training.descriptions.order.ranking import RULES, permutation, unpack
from ai.training.descriptions.order.write import compile_writer, teaching

if TYPE_CHECKING:
    from ai.training.descriptions.order.delete.write import Decision
    from ai.training.descriptions.order.prepare import Order


class Reply(NamedTuple):
    """One selected order, together with all ties before alphabetical resolution."""

    text: str
    ties: int


def normalized(text: str) -> str:
    """Use the same written Masses as the corpus comparisons."""
    result = tokenize(text).casefold()
    if not result:
        raise ValueError("Both rows must contain at least one token")
    return result


def projection(pairs: Path, folder: Path) -> Path:
    """Allow an alternative file of paragraph and short text, separated by a tab."""
    target = folder / "custom"
    count = 0
    with (
        pairs.open(encoding="utf-8") as source,
        target.open("w", encoding="utf-8") as out,
    ):
        for i, row in enumerate(source):
            paragraph, short = row.rstrip("\n").split("\t")
            item = observed(i, normalized(paragraph), normalized(short))
            out.write(item.line(hidden=False))
            count += 1
    if not count:
        raise ValueError("The teaching text has no rows")
    return target


def predict_spellings(
    folder: Path, sources: list[Path], paragraph: str, bag: Order
) -> dict[str, Decision]:
    """Present only one request. Its word order has been discarded."""
    request = folder / "dev.asks"
    request.write_text(" ".join(bag) + "\t" + paragraph + "\n", encoding="utf-8")
    propose("dev", folder, sources, compile_proposer(folder))
    (item,) = read("dev", folder)
    return item.choices


def read_orders(bag: Order, line: str) -> dict[str, Reply]:
    """Decode winner ranks directly, without supplying an answer reference."""
    n, _, *columns = line.rstrip("\n").split("\t")
    result: dict[str, Reply] = {}
    for rule, field in zip(RULES, columns, strict=True):
        indices = unpack(field, int(n))
        result[rule] = Reply(" ".join(permutation(bag, indices[0])), len(indices))
    return result


def orders(
    folder: Path, sources: list[Path], paragraph: str, bags: set[Order]
) -> dict[Order, dict[str, Reply]]:
    """Order each unique proposed bag, giving no information about its origin."""
    requests = folder / "requests"
    choices = folder / "orders"
    result: dict[Order, dict[str, Reply]] = {}
    work = []
    with requests.open("w", encoding="utf-8") as stream:
        for bag in sorted(bags):
            if len(set(bag)) == 1:
                result[bag] = dict.fromkeys(RULES, Reply(" ".join(bag), 1))
            else:
                work.append(bag)
                stream.write(observed(0, paragraph, " ".join(bag)).line(hidden=True))
    if work:
        command = [compile_writer(folder), requests, choices, "-", *sources]
        subprocess.run(command, check=True)
        with choices.open(encoding="utf-8") as lines:
            if next(lines).split() != ["count", "observed", *RULES]:
                raise ValueError("Unexpected order interface")
            for bag, line in zip(work, lines, strict=True):
                result[bag] = read_orders(bag, line)
    return result


def ask(
    folder: Path, sources: list[Path], paragraph: str, words: str, *, missing: bool
) -> None:
    """Show one completion per comparison, including passes and ties."""
    prose = normalized(paragraph)
    bag = tuple(sorted(normalized(words).split()))
    if not 2 <= len(bag) + int(missing) <= MAXIMUM:
        raise ValueError("The completed row should have two through seven tokens")
    if not missing:
        choices = orders(folder, sources, prose, {bag})[bag]
        print("rule", "order ties", "answer", sep="\t")
        for method, answer in choices.items():
            print(method, answer.ties, answer.text, sep="\t")
        return
    proposals = predict_spellings(folder, sources, prose, bag)
    completed = {
        y.word: tuple(sorted((*bag, y.word))) for y in proposals.values() if y.word
    }
    results = orders(folder, sources, prose, set(completed.values()))
    print("rule", "new word", "word ties", "order ties", "answer", sep="\t")
    for method in METHODS:
        decision = proposals[method]
        if decision.word:
            chosen = results[completed[decision.word]]["joint"]
            print(
                method, decision.word, decision.ties, chosen.ties, chosen.text, sep="\t"
            )
        else:
            print(method, "", 0, 0, "[pass]", sep="\t")


def main() -> None:
    """Default to the complete Wikipedia teaching projection."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paragraph", required=True)
    parser.add_argument(
        "--words", required=True, help="Include punctuation. The order is ignored."
    )
    parser.add_argument(
        "--missing", action="store_true", help="Infer one more Mass before ordering."
    )
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument(
        "--pairs",
        type=Path,
        help="Teach only from local paragraph TAB description rows.",
    )
    inputs.add_argument(
        "--reduced",
        action="store_true",
        help="Use only the reduced development teaching set.",
    )
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        if args.pairs:
            sources = [projection(args.pairs, folder)]
        else:
            sources = teaching("dev" if args.reduced else "dev-full", WORK)
        if any(not p.is_file() for p in sources):
            parser.error("Prepare the training projection or use --pairs")
        ask(folder, sources, args.paragraph, args.words, missing=args.missing)


if __name__ == "__main__":
    main()
