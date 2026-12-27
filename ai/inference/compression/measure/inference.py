"""Compare independent CPU processes running dense and streamed language models."""

from __future__ import annotations

import argparse
import csv
import json
import resource
import subprocess
import sys
from importlib import import_module
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter
from typing import TYPE_CHECKING

import torch
from ai.inference.compression.archive import Archive
from ai.inference.compression.runtime import reference, stream

if TYPE_CHECKING:
    from typing import IO

    from torch import Tensor, nn

TEXT = Path(__file__).resolve().parents[3] / "inference.md"
# Four batches of four independent prompts, then two one-token cache updates.
BATCHES = 4
BATCH = 4
LENGTH = 64
STEPS = 2


def inputs(directory: Path, path: Path) -> Tensor:
    """Use identical batches for the bitwise comparison and language controls."""
    tokenizer = import_module("tokenizers").Tokenizer.from_file(
        str(directory / "tokenizer.json")
    )
    count = BATCHES * BATCH * LENGTH
    ids = tokenizer.encode(path.read_text(encoding="utf-8")).ids[:count]
    if len(ids) != count:
        raise ValueError(f"Need at least {count} tokens from {path}")
    return torch.tensor(ids).view(BATCHES, BATCH, LENGTH)


def _compare(logits: Tensor, file: IO[bytes], *, writing: bool) -> None:
    if not logits.isfinite().all():
        raise ValueError("Nonfinite logits in benchmark")
    view = memoryview(logits.contiguous().view(torch.uint8).numpy()).cast("B")
    if writing:
        file.write(view)
    else:
        for start in range(0, len(view), 2**20):
            part = view[start : start + 2**20]
            if file.read(len(part)) != part:
                raise ValueError("Logit bits differ from reference")


@torch.inference_mode()
def _batch(
    model: nn.Module, ids: Tensor, file: IO[bytes], *, writing: bool
) -> tuple[float, list[float], int]:
    cache = None
    times = []
    checked = 0
    supplied = ids
    for _ in range(STEPS + 1):
        start = perf_counter()
        result = model(supplied, past_key_values=cache, use_cache=True)
        times.append(1000 * (perf_counter() - start))
        logits: Tensor = result.logits
        if logits.shape[:2] != supplied.shape:
            raise ValueError("Unexpected logit shape")
        checked += logits.numel()
        _compare(logits, file, writing=writing)
        supplied = logits[:, -1, :].argmax(-1, keepdim=True)
        cache = result.past_key_values
        del result, logits
    return times[0], times[1:], checked


def _worker(
    directory: Path, archive_name: str, output: Path, path: Path, *, dense: bool
) -> None:
    torch.set_num_threads(4)
    ids = inputs(directory, path)
    prefill = []
    decode = []
    total = 0
    with (
        (directory / archive_name).open("rb") as file,
        output.open("xb" if dense else "rb") as logits,
    ):
        archive = Archive(file)
        dtype = {"F16": torch.float16, "F32": torch.float32, "BF16": torch.bfloat16}[
            next(t.dtype for t in archive.info.values() if len(t.shape) == 2)
        ]
        model = reference(directory, dtype) if dense else stream(directory, archive)
        for batch in ids:
            ms, step, n = _batch(model, batch, logits, writing=dense)
            prefill.append(ms)
            decode.extend(step)
            total += n
        if not dense and (
            logits.read(1) or any(not p.is_meta for p in model.parameters())
        ):
            raise ValueError("Incomplete logit check or unreleased dense parameter")
    print(
        json.dumps(
            {
                "count": total,
                "dtype": str(dtype),
                "prefill_ms": round(median(prefill[1:]), 2),
                "decode_ms": round(median(decode[STEPS:]), 2),
                "peak_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            }
        )
    )


def main() -> None:
    """Run each process separately so peak RSS includes one model only."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", nargs="+", type=Path)
    parser.add_argument("--archive", default="model.axwt")
    parser.add_argument("--text", type=Path, default=TEXT)
    parser.add_argument("--worker", choices=("dense", "stream"))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.worker:
        _worker(
            args.directories[0],
            args.archive,
            args.output,
            args.text,
            dense=args.worker == "dense",
        )
        return
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        [
            "model",
            "dtype",
            "logits",
            "dense_prefill_ms",
            "stream_prefill_ms",
            "dense_decode_ms",
            "stream_decode_ms",
            "dense_peak_kib",
            "stream_peak_kib",
        ]
    )
    for directory in args.directories:
        with TemporaryDirectory() as work:
            runs = []
            for mode in ("dense", "stream"):
                cmd = [
                    sys.executable,
                    "-m",
                    "ai.inference.compression.measure.inference",
                    str(directory),
                    "--archive",
                    args.archive,
                    "--text",
                    str(args.text),
                    "--worker",
                    mode,
                    "--output",
                    str(Path(work) / "logits"),
                ]
                runs.append(json.loads(subprocess.check_output(cmd)))
        a, b = runs
        if a["dtype"] != b["dtype"] or a["count"] != b["count"]:
            raise ValueError("Incompatible results")
        writer.writerow(
            [
                directory.name,
                a["dtype"],
                a["count"],
                *(
                    run[key]
                    for key in ("prefill_ms", "decode_ms", "peak_kib")
                    for run in runs
                ),
            ]
        )
        sys.stdout.flush()


if __name__ == "__main__":
    main()
