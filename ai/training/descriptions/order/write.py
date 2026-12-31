"""Build the enumerator and collect complete open answers before rival choices."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.descriptions.order.prepare import WORK

STUDIES = ("dev", "reserve", "dev-full", "test")


def data(study: str) -> str:
    """Share exactly the same requests for the two development studies."""
    if study not in STUDIES:
        raise ValueError(f"Unknown study {study}")
    return study.removesuffix("-full")


def teaching(study: str, folder: Path) -> list[Path]:
    """Reserve and development get just the restricted teaching sample."""
    data(study)
    sources = [folder / "teach"]
    if study in {"test", "dev-full"}:
        sources.append(folder / "extra")
    return sources


def compile_writer(destination: Path) -> Path:
    """Compile just the answer process."""
    executable = destination / "write"
    source = Path(__file__).with_name("write.cpp")
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Werror",
            source,
            "-o",
            executable,
        ],
        check=True,
    )
    return executable


def write(study: str, folder: Path, executable: Path) -> None:
    """Each invocation reads one question file and its teaching text."""
    split = data(study)
    sources = teaching(study, folder)
    with TemporaryDirectory(dir=folder) as tmp:
        directory = Path(tmp)

        def publish(kind: str, rivals: Path | None = None) -> None:
            suffix = "two" if rivals else "open"
            output = directory / f"{study}{kind}.{suffix}"
            requests = folder / f"{split}{kind}.asks"
            subprocess.run(
                [executable, requests, output, rivals or "-", *sources],
                check=True,
            )
            output.replace(folder / output.name)

        if study != "reserve":
            publish("")
        publish(".paired")
        publish(".paired", folder / f"{split}.paired.rivals")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", choices=STUDIES)
    setting = parser.parse_args().study
    with TemporaryDirectory(dir=WORK) as temporary:
        write(setting, WORK, compile_writer(Path(temporary)))
