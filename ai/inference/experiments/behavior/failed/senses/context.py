"""Ask which of two contextual occurrences is closer to a third occurrence."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from importlib import import_module
from itertools import combinations
from pathlib import Path
from typing import TYPE_CHECKING

import torch
from ai.inference.experiments.behavior.failed.witness.verify import verify_files
from ai.inference.experiments.compression.tokens.basis import (
    incident,
    neighbors,
    reduce_facts,
)
from ai.inference.experiments.compression.tokens.learn import rows
from ai.inference.experiments.compression.tokens.reduce import distances, mismatches

if TYPE_CHECKING:
    from torch import Tensor


def cases(filename: str = "contexts.csv") -> dict[str, list[tuple[str, str]]]:
    """Read the paired prefixes with two intended senses per token."""
    grouped: defaultdict[str, list[tuple[str, str]]] = defaultdict(list)
    with Path(__file__).with_name(filename).open(encoding="utf-8") as f:
        records = csv.reader(f)
        next(records)
        for token, sense, prefix in records:
            grouped[token].append((sense, prefix))
    return dict(grouped)


def evaluate(table: Tensor, labels: list[str]) -> tuple[int, int, int, int]:
    """Withhold every premise at each anchor, then check the forced questions."""
    n = len(labels)
    values = distances(rows(table))
    supplied = neighbors(n, values)
    hits = ties = forced = forced_hits = 0
    for a, edges in enumerate(incident(n)):
        start = a * (n - 2)
        # Every premise here has a different anchor. No labels enter the proof.
        other = reduce_facts(n, supplied[:start] + supplied[start + n - 2 :])
        targets = dict(zip((t for t in range(n) if t != a), edges, strict=True))
        for b, c in combinations(targets, 2):
            if (labels[b] == labels[a]) == (labels[c] == labels[a]):
                continue
            i, j = targets[b], targets[c]
            if labels[b] != labels[a]:
                i, j = j, i
            hits += values[i] < values[j]
            ties += values[i] == values[j]
            prediction = other.compare(i, j)
            if prediction is not None:
                if prediction != (values[i] > values[j]) - (values[i] < values[j]):
                    raise AssertionError(
                        "A deduction disagrees with the actual distance"
                    )
                forced += 1
                forced_hits += prediction < 0
    return hits, ties, forced, forced_hits


def _changes(conditions: list[Tensor], labels: list[str], reference: Tensor) -> None:
    batch = torch.stack(conditions, dim=1)
    trials = [evaluate(table, labels)[0] for table in batch]
    if mismatches(len(labels), distances(rows(batch[0])), distances(rows(reference))):
        raise AssertionError("The batched baseline changed a comparison")
    print(
        "Original, all zero, minimum and maximum after a single deletion",
        trials[0],
        trials[1],
        min(trials[2:]),
        max(trials[2:]),
        flush=True,
    )


@torch.inference_mode()
def experiment(path: Path, *, intervene: bool = False) -> None:
    """Measure the last token at input, after contextualization and in a control."""
    verify_files(path)
    tokenizer = import_module("tokenizers").Tokenizer.from_file(
        str(path / "tokenizer.json")
    )
    model = (
        import_module("transformers")
        .AutoModelForCausalLM.from_pretrained(
            path,
            local_files_only=True,
            dtype=torch.float32,
        )
        .eval()
    )

    def _intervene(ids: list[int]) -> Tensor:
        """Zero each coefficient individually, changing only the last token."""
        if ids[-1] in ids[:-1]:
            raise ValueError("The anchor must occur only once")
        base: Tensor = model.get_input_embeddings()(torch.tensor(ids))
        width = base.shape[1]
        single = base[-1].repeat(width, 1)
        single.fill_diagonal_(0.0)
        # Include the unmodified row and a fully zeroed row as controls.
        inputs = torch.cat([base[-1:], torch.zeros_like(base[-1:]), single])
        results = []
        for start in range(0, len(inputs), 64):
            batch = inputs[start : start + 64]
            points = base.repeat(len(batch), 1, 1)
            points[:, -1] = batch
            output = model.gpt_neox(inputs_embeds=points, use_cache=False)
            results.append(output.last_hidden_state[:, -1].clone())
        return torch.cat(results)

    for token, group in cases().items():
        labels, texts = zip(*group, strict=True)
        for word in [token, "word"]:
            (index,) = tokenizer.encode(" " + word).ids
            initial: Tensor = model.get_input_embeddings().weight[index]
            vectors = []
            conditions = []
            for prefix in texts:
                ids = tokenizer.encode(prefix + " " + word).ids
                if ids != [*tokenizer.encode(prefix).ids, index]:
                    raise ValueError("The endpoint must be the same single token")
                states = model.gpt_neox(
                    torch.tensor([ids]), output_hidden_states=True, use_cache=False
                ).hidden_states
                if not torch.equal(states[0][(0, -1)], initial):
                    raise AssertionError("Context changed the initial embedding")
                vectors.append(states[-1][(0, -1)])
                if intervene and word == token:
                    conditions.append(_intervene(ids))
            print(
                token, word, *evaluate(torch.stack(vectors), list(labels)), flush=True
            )
            if conditions:
                _changes(conditions, list(labels), torch.stack(vectors))


def main() -> None:
    """Run the six comparisons on the pinned model."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pythia", type=Path)
    parser.add_argument("--intervene", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(4)
    print("token endpoint matched ties forced forced_matched")
    experiment(args.pythia, intervene=args.intervene)


if __name__ == "__main__":
    main()
