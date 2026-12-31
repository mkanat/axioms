"""Keep randomly updated output files in anonymous memory on Linux.

The writer and verifier are exactly the ordinary binaries. During each run
only the scratch files differ. After the process exits, copy final tables
sequentially to ordinary files or verify them against a previous run.
"""

from __future__ import annotations

import filecmp
import os
import shutil
import subprocess
import tempfile
from contextlib import ExitStack, contextmanager
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.prose.literal.confirm import options, tool
from ai.training.prose.literal.write import OUTPUTS, compile_writer

if TYPE_CHECKING:
    from collections.abc import Generator


@contextmanager
def memory(
    folder: Path, names: tuple[str, ...]
) -> Generator[tuple[int, ...], None, None]:
    """Give each scratch table its own zero-initialized in-memory file."""
    with ExitStack() as cleanup:
        descriptors = []
        for name in names:
            fd = os.memfd_create(name)
            cleanup.callback(os.close, fd)
            (folder / name).symlink_to(f"/proc/self/fd/{fd}")
            descriptors.append(fd)
        yield tuple(descriptors)


def run(base: Path, split: str, workers: int, *, check: bool, confirm: bool) -> None:
    """Release the memory immediately after the final sequential copies."""
    output = base / "prose" / "literal"
    output.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=output) as temp:
        folder = Path(temp)
        if confirm:
            files = ("extra",)
            scratch = files
            command = [
                tool(folder, "confirm"),
                base,
                split,
                folder / "extra",
                str(workers),
            ]
        else:
            files = OUTPUTS
            scratch = ("one", "one.offsets", "three", "three.offsets")
            command = [
                compile_writer(folder),
                base / "links" / "index",
                base / "prose" / "train" / "pages",
                base / "prose" / split,
                folder,
                str(workers),
                "0",
            ]
        with memory(folder, scratch) as descriptors:
            subprocess.run(command, pass_fds=descriptors, check=True)
            for name in files:
                src = folder / name
                if check:
                    if not filecmp.cmp(src, output / f"{split}.{name}", shallow=False):
                        raise ValueError(("Different output", name))
                    print(name, src.stat().st_size, "bytes matched")
                elif name in scratch:
                    shutil.copyfile(src, folder / (name + ".copy"))
            if not check:
                for name in files:
                    source = folder / (name + ".copy" if name in scratch else name)
                    source.replace(output / f"{split}.{name}")


if __name__ == "__main__":
    parser = options(__doc__)
    parser.add_argument("--workers", type=int, choices=(1, 2), default=2)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--confirm", action="store_true")
    args = parser.parse_args()
    run(args.base, args.split, args.workers, check=args.check, confirm=args.confirm)
