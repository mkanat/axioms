"""Measure one named contrast per occurrence in real Pythia representations."""

from __future__ import annotations

import argparse
import json
from importlib import import_module
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple, override

import torch
from ai.inference.experiments.behavior.failed.landmarks.contrast import (
    collections,
    fit,
    predict,
    replay,
    score,
)
from ai.inference.experiments.behavior.failed.landmarks.projection import Observer
from ai.inference.experiments.behavior.failed.senses.context import cases
from ai.inference.experiments.behavior.failed.witness.verify import verify_files
from ai.inference.experiments.compression.tokens.learn import rows
from ai.inference.experiments.compression.tokens.reduce import integer_rows

if TYPE_CHECKING:
    from ai.inference.experiments.behavior.failed.landmarks.contrast import (
        Contrast,
        Query,
    )
    from ai.inference.experiments.behavior.failed.landmarks.projection import Mark
    from torch import Tensor


class Measurements(NamedTuple):
    """Results for one word, one representation and the same two references."""

    labels: int
    signs_alone: int
    questions: int
    bits: int
    certified: int
    total: int


def _direct(
    points: list[list[int]], left: list[int], right: list[int], query: Query
) -> int:
    """Check the hidden answer by forming the real full-dimensional mark."""
    i, j, *rest = query
    # Work in units one quarter as large to preserve the two midpoints.
    x = [p + q for p, q in zip(points[i], points[j], strict=True)]
    if rest:
        x = [p + 2 * q for p, q in zip(x, points[rest[0]], strict=True)]
    else:
        x = [2 * p for p in x]
    a = sum((p - 4 * q) ** 2 for p, q in zip(x, left, strict=True))
    b = sum((p - 4 * q) ** 2 for p, q in zip(x, right, strict=True))
    return (a > b) - (a < b)


class Recorder(Observer):
    """Save just the comparison signs, one transcript per test occurrence."""

    def __init__(self, point: list[int], left: list[int], right: list[int]) -> None:
        """Use the same two reference marks for every test occurrence."""
        super().__init__(point, left, right)
        self.answers = ""

    @override
    def ask(self, x: Mark, left: Mark, right: Mark) -> int:
        """Record a sign only when the learner asks a new question."""
        value = super().ask(x, left, right)
        self.answers += "L=R"[value + 1]
        return value


def _verify(
    fitted: Contrast, points: list[list[int]], left: list[int], right: list[int]
) -> tuple[int, int, int]:
    """Evaluate each held-out Collection after the positions have been frozen."""
    weights = fitted.weights()
    signs = [t.choice() for t in fitted.bounds]
    certified = total = same = 0
    for query in collections(len(points)):
        total += 1
        same += len({signs[i] for i in query}) == 1
        predicted = predict(fitted.bounds, query)
        if predicted is None:
            continue
        actual = _direct(points, left, right, query)
        value = score(weights, query)
        if predicted != actual or (value > 0) - (value < 0) != actual:
            raise AssertionError("A predicted or executed answer changed")
        certified += 1
    return same, certified, total


def measure(table: Tensor, labels: list[str]) -> tuple[Measurements, list[str]]:
    """Use eight reference examples, then predict combinations of sixteen others."""
    data = integer_rows(rows(table))
    if len(data) != len(labels) or len(labels) != 24 or len(set(labels)) != 2:
        raise ValueError("Expected 24 occurrences and two labels")

    def reference(*, positive: bool) -> list[int]:
        group = [
            r
            for r, s in zip(data[:8], labels[:8], strict=True)
            if (s == labels[0]) == positive
        ]
        if len(group) != 4:
            raise ValueError("Each reference mark must be a balanced tree of four")
        return [sum(v) for v in zip(*group, strict=True)]

    # Four times every coordinate, including the held-out cases.
    left, right = reference(positive=False), reference(positive=True)
    points = [[4 * p for p in v] for v in data[8:]]
    observers = [Recorder(x, left, right) for x in points]
    original = fit([o.ask for o in observers])
    answers = [o.answers for o in observers]
    fitted = replay(answers)
    if fitted != original:
        raise AssertionError("The signs did not reproduce the positions")
    for bound, observer in zip(fitted.bounds, observers, strict=True):
        t = observer.exact()
        if not (bound.low < t < bound.high or bound.low == t == bound.high):
            raise AssertionError("Position outside the inferred interval")
    hits = sum(
        t.choice() == (1 if label == labels[0] else -1)
        for t, label in zip(fitted.bounds, labels[8:], strict=True)
    )
    same, certified, total = _verify(fitted, points, left, right)
    report = Measurements(
        hits, same, sum(map(len, answers)), fitted.bits, certified, total
    )
    return report, answers


@torch.inference_mode()
def experiment(path: Path) -> dict[str, list[str]]:
    """Compare a static mean, a contextual state and a neutral endpoint control."""
    verify_files(path)
    tok = import_module("tokenizers").Tokenizer.from_file(str(path / "tokenizer.json"))
    model = (
        import_module("transformers")
        .AutoModelForCausalLM.from_pretrained(
            path, local_files_only=True, dtype=torch.float32
        )
        .eval()
    )
    initial, new = cases(), cases("held_out.csv")
    saved = {}
    print("token representation", *Measurements._fields)
    for token, examples in initial.items():
        group = [*examples, *new[token]]
        labels = [s for s, _ in group]
        for mode in ("mean", "final", "word"):
            endpoint = "word" if mode == "word" else token
            (index,) = tok.encode(" " + endpoint).ids
            vectors: list[Tensor] = []
            for _, prefix in group:
                ids = tok.encode(prefix + " " + endpoint).ids
                if ids != [*tok.encode(prefix).ids, index]:
                    raise ValueError("The last token must be unambiguous")
                inputs = torch.tensor([ids])
                if mode == "mean":
                    vector: Tensor = (
                        model.get_input_embeddings()(inputs)[0].double().mean(dim=0)
                    )
                else:
                    vector = model.gpt_neox(inputs, use_cache=False).last_hidden_state[
                        (0, -1)
                    ]
                vectors.append(vector.clone())
            result, answers = measure(torch.stack(vectors), labels)
            print(token, mode, *result, flush=True)
            if mode == "final":
                saved[token] = answers
    return saved


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pythia", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    torch.set_num_threads(4)
    data = experiment(args.pythia)
    if args.output is not None:
        args.output.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
