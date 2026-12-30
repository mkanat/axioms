"""Vary the maximum decoding span and the prediction precision independently."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from ai.inference.experiments.algorithms.compiler.functions import fit
from ai.inference.experiments.functional.factor import study


def measure(folder: Path, path: Path, rank: int) -> None:
    """Recreate the winning predictor and compare two conditional codes."""
    matrix, _ = fit.load(path.read_bytes())
    symbols = study.triangle(matrix) - 1
    model = study.encode(*study.train(matrix), rank, 16)
    contexts = study.predict(model)
    for span in (32, 128, 1024, 8192, 65536):
        for step in (16, 1):
            args = [str(folder / f"coder{span}"), str(len(symbols))]
            output = subprocess.run(
                args,
                input=symbols.tobytes() + (contexts // step).tobytes(),
                stdout=subprocess.PIPE,
                check=True,
            )
            size = int(output.stdout)
            print(
                path.parent.name,
                rank,
                span,
                16 // step,
                size,
                len(model) + size,
                sep=",",
                flush=True,
            )


if __name__ == "__main__":
    print("table,rank,span,bins_per_rank,ans,ans_total", flush=True)
    measure(Path(sys.argv[1]), Path(sys.argv[2]), 224)
    measure(Path(sys.argv[1]), Path(sys.argv[3]), 160)
