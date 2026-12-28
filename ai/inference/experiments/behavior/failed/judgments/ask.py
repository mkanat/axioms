"""Ask a frozen language model each comparison in both presentation orders."""

from __future__ import annotations

import argparse
import csv
import hashlib
import sys
from dataclasses import dataclass
from importlib import import_module
from itertools import batched, combinations
from pathlib import Path
from typing import TYPE_CHECKING

import torch
from ai.inference.experiments.behavior.failed.judgments.words import (
    FRESH,
    WORDS,
    questions,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

    from ai.inference.experiments.behavior.failed.judgments.words import Question
    from torch import Tensor

PROMPT = (
    "Which is more similar to {anchor}, {left} or {right}? "
    "Reply with just the word, or equal if both are equally similar."
)
PARAPHRASE = (
    "Is {anchor} more similar to {left} or to {right}? Give only the chosen word. "
    "If the two are equally similar, say equal."
)


@dataclass(frozen=True)
class Study:
    """Specify the tokens and wording before collecting any judgments."""

    words: tuple[str, ...]
    wording: str


ORIGINAL = Study(WORDS, PROMPT)
STUDIES = {
    "original": ORIGINAL,
    "paraphrase": Study(WORDS, PARAPHRASE),
    "fresh": Study(FRESH, PROMPT),
    "fresh-paraphrase": Study(FRESH, PARAPHRASE),
}


@dataclass(frozen=True)
class Measurement:
    """Record both a constrained choice and the full vocabulary winner."""

    choice: str
    scores: tuple[float, float, float]
    margin: float
    winner: int | None
    full_margin: float
    digest: str


def measure(
    options: tuple[str, str, str], ids: list[int], logits: Tensor
) -> Measurement:
    """Abstain on a numerical tie. Only choosing 'equal' asserts equality."""
    if not logits.isfinite().all():
        raise ValueError("Nonfinite logit")
    scores = logits[ids]
    top, indices = scores.topk(2)
    full, tokens = logits.topk(2)
    return Measurement(
        options[int(indices[0])] if top[0] > top[1] else "abstain",
        (float(scores[0]), float(scores[1]), float(scores[2])),
        float(top[0]) - float(top[1]),
        int(tokens[0]) if full[0] > full[1] else None,
        float(full[0]) - float(full[1]),
        hashlib.sha256(logits.contiguous().numpy().tobytes()).hexdigest(),
    )


@torch.inference_mode()
def ask(
    directory: Path,
    *,
    edit: Callable[[Tensor, list[int], Tensor], None] | None = None,
    input_only: bool = False,
    dtype: torch.dtype = torch.float32,
    study: Study = ORIGINAL,
) -> Iterator[tuple[Question, Measurement, Measurement]]:
    """Return the selected word for each display, never averaging the logits."""
    hf = import_module("transformers")
    tokenizer = hf.AutoTokenizer.from_pretrained(directory, local_files_only=True)
    model = hf.AutoModelForCausalLM.from_pretrained(
        directory, local_files_only=True, dtype=dtype
    ).eval()
    if directory.name == "instruct":
        template: str = (
            tokenizer.apply_chat_template(
                [{"role": "user", "content": study.wording}],
                tokenize=False,
                add_generation_prompt=True,
            )
            + "Answer:"
        )
    else:
        template = study.wording + "\nAnswer:"

    def encode(text: str) -> list[int]:
        tokens: list[int] = tokenizer.encode(text, add_special_tokens=False)
        return tokens

    ids: dict[str, int] = {}
    for word in (*study.words, "equal"):
        (ids[word],) = encode(" " + word)
    if len(set(ids.values())) != len(ids):
        raise ValueError("Each answer needs a distinct token")
    if edit is not None:
        if input_only:
            # Keep the classifier's original parameters when the two modules
            # share weights. The input copy starts bit-identical.
            model.get_input_embeddings().weight = torch.nn.Parameter(
                model.get_input_embeddings().weight.detach().clone(),
                requires_grad=False,
            )
        edit(
            model.get_input_embeddings().weight,
            [ids[w] for w in study.words],
            model.get_output_embeddings().weight,
        )
    print(directory.name, ids, file=sys.stderr, flush=True)
    catalog = (q for triple in combinations(study.words, 3) for q in questions(*triple))
    for batch in batched(catalog, 16):
        prompts: list[list[int]] = []
        candidates: list[list[int]] = []
        options: list[tuple[str, str, str]] = []
        for anchor, x, y in batch:
            for left, right in ((x, y), (y, x)):
                text = template.format(anchor=anchor, left=left, right=right)
                prefix = encode(text)
                answers = (left, right, "equal")
                if ids[anchor] not in prefix or any(
                    ids[w] not in prefix or encode(text + " " + w) != [*prefix, ids[w]]
                    for w in answers
                ):
                    raise ValueError("Concept or answer spans multiple tokens")
                prompts.append(prefix)
                options.append(answers)
                candidates.append([ids[w] for w in answers])
        # Every prompt for this model has the same length. No padding or sampling.
        logits: Tensor = model(
            torch.tensor(prompts), use_cache=False, logits_to_keep=1
        ).logits
        for i, q in enumerate(batch):
            j = 2 * i
            yield (
                q,
                measure(options[j], candidates[j], logits[(j, -1)]),
                measure(options[j + 1], candidates[j + 1], logits[(j + 1, -1)]),
            )


def main() -> None:
    """Write one row per question, preserving both original answers."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", type=Path, nargs="+")
    parser.add_argument("--study", choices=STUDIES, default="original")
    args = parser.parse_args()
    torch.set_num_threads(4)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("model", "anchor", "left", "right", "answer", "swapped"))
    for path in args.directories:
        for q, original, swapped in ask(path, study=STUDIES[args.study]):
            writer.writerow((path.name, *q, original.choice, swapped.choice))
        sys.stdout.flush()


if __name__ == "__main__":
    main()
