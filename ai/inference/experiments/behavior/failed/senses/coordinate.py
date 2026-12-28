"""Test whether one contextual coordinate separates two senses on new examples."""

from __future__ import annotations

import argparse
from importlib import import_module
from itertools import combinations
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

import torch
from ai.inference.experiments.behavior.failed.senses.context import cases
from ai.inference.experiments.behavior.failed.witness.verify import verify_files
from ai.inference.experiments.compression.tokens.learn import rows
from ai.inference.experiments.compression.tokens.reduce import contributions

if TYPE_CHECKING:
    from torch import Tensor

type Examples = list[tuple[str, str]]


class Scores(NamedTuple):
    """Count correct strict judgments. Labels only define which side should win."""

    count: int
    full: int
    one: list[int]
    omitted: list[int]
    changed: list[int]


def score(table: Tensor, labels: list[str], anchors: range) -> Scores:
    """Use the first eight occurrences as references for all anchors."""
    pairs = combinations(range(len(labels)), 2)
    parts = dict(zip(pairs, contributions(rows(table)), strict=True))
    width = table.shape[1]
    one = [0] * width
    omitted = [0] * width
    changed = [0] * width
    count = full = 0
    for a in anchors:
        same = [i for i in range(8) if i != a and labels[i] == labels[a]]
        other = [i for i in range(8) if labels[i] != labels[a]]
        for b in same:
            near = parts[(min(a, b), max(a, b))]
            for c in other:
                far = parts[(min(a, c), max(a, c))]
                gap = sum(far) - sum(near)
                count += 1
                full += gap > 0
                for j, (p, q) in enumerate(zip(near, far, strict=True)):
                    one[j] += q > p
                    omitted[j] += gap > q - p
                    changed[j] += (gap > 0) != (gap > q - p) or (gap < 0) != (
                        gap < q - p
                    )
    return Scores(count, full, one, omitted, changed)


def perfect_partitions(table: Tensor) -> int:
    """Count the distinct balanced splits perfectly separated by any one axis."""
    if len(table) != 8:
        raise ValueError("Expected two groups of four")
    splits = set()
    for column in zip(*rows(table), strict=True):
        ordered = sorted(range(8), key=column.__getitem__)
        # Scale to integers to check the exact distance gaps.
        ratios = [column[i].as_integer_ratio() for i in ordered]
        scale = max(q for _, q in ratios)
        x = [p * (scale // q) for p, q in ratios]
        if x[4] - x[3] > max(x[3] - x[0], x[7] - x[4]):
            # A partition and its complement ask exactly the same questions.
            splits.add(frozenset(ordered[:4] if 0 in ordered[:4] else ordered[4:]))
    return len(splits)


@torch.inference_mode()
def experiment(path: Path) -> None:
    """Select one axis per token from eight prefixes before testing on sixteen."""
    verify_files(path)
    tokenizer = import_module("tokenizers").Tokenizer.from_file(
        str(path / "tokenizer.json")
    )
    model = (
        import_module("transformers")
        .AutoModelForCausalLM.from_pretrained(
            path, local_files_only=True, dtype=torch.float32
        )
        .eval()
    )

    def represent(endpoint: str, group: Examples) -> Tensor:
        (index,) = tokenizer.encode(" " + endpoint).ids
        vectors = []
        for _, prefix in group:
            ids = tokenizer.encode(prefix + " " + endpoint).ids
            if ids != [*tokenizer.encode(prefix).ids, index]:
                raise ValueError("The endpoint must be the same single token")
            state: Tensor = model.gpt_neox(
                torch.tensor([ids]), use_cache=False
            ).last_hidden_state
            vectors.append(state[(0, -1)].clone())
        return torch.stack(vectors)

    development, held_out = cases(), cases("held_out.csv")
    if development.keys() != held_out.keys():
        raise ValueError("The token sets differ")
    print(
        "word index train_one train_full n_perfect n_splits test_one test_full test_rest test_word"
        " changed test_word_one min_best max_best"
    )
    for word, group in development.items():
        labels = [label for label, _ in group]
        training = represent(word, group)
        train = score(training, labels, range(8))
        j = max(range(len(train.one)), key=train.one.__getitem__)

        novel = held_out[word]
        all_cases = group + novel
        labels.extend(label for label, _ in novel)
        if (
            len(group) != 8
            or len(novel) != 16
            or len({text for _, text in all_cases}) != 24
            or len(set(labels)) != 2
            or any(
                labels[:8].count(s) != 4 or labels[8:].count(s) != 8
                for s in set(labels)
            )
        ):
            raise ValueError("Expected disjoint balanced groups")
        test = score(
            torch.cat([training, represent(word, novel)]), labels, range(8, 24)
        )
        neutral = score(represent("word", all_cases), labels, range(8, 24))
        if train.count != 96 or test.count != 256:
            raise AssertionError("Unexpected number of judgments")
        tied = [test.one[k] for k, hits in enumerate(train.one) if hits == train.one[j]]
        print(
            word,
            j,
            train.one[j],
            train.full,
            train.one.count(train.count),
            perfect_partitions(training),
            test.one[j],
            test.full,
            test.omitted[j],
            neutral.full,
            test.changed[j],
            neutral.one[j],
            min(tied),
            max(tied),
            flush=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pythia", type=Path)
    args = parser.parse_args()
    torch.set_num_threads(4)
    experiment(args.pythia)
