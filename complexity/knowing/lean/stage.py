"""Stage the required PaperLib and Cslib Frontier sources for Lean 4.37."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent / ".lake"
UPSTREAM = ROOT / "sources" / "google-formal-papers"
OUTPUT = ROOT / "imports"
IMPORT = re.compile(
    r"^(?:(?:public|private|meta) )*import (?:all )?([\w.]+)", re.MULTILINE
)
BASE = "PaperLib.Computability.Complexity"
NOTE = (
    "-- Selected unary coding sections from the pinned PaperLib sources by stage.py.\n"
)


def codec_only(module: str, text: str) -> str:
    """Keep the unary codec, omitting the MNAE instances and graph transfer.

    These two modules normally import the Jordan curve theorem via string
    graphs. The selected declaration bodies and their proofs stay verbatim.
    """
    if module == BASE + ".NotAllEqualSAT.Defs":
        first = text.index("/-! ### Section 2: Canonical Prefix-Free Unary")
        stop = text.index("/-- Canonical bit-string encoding of", first)
        return (
            NOTE
            + """module

public import Mathlib.Basic.Finite.Sum
public import Mathlib.Algebra.Order.BigOperators.Group.Finset
public import PaperLib.Computability.Complexity.KarpReduction.Basic

@[expose] public section

namespace Computability

"""
            + text[first:stop]
            + "end Computability\n"
        )
    if module == BASE + ".NotAllEqualSAT.PolyTime":
        first = text.index("@[expose] public section")
        stop = text.index("/-! ### Section 3: Decoding", first)
        return (
            NOTE + text[: text.index("/-!")] + text[first:stop] + "end Computability\n"
        )
    return text


def prepare_frontier() -> None:
    """Add missing imports in a private copy of the required Cslib Frontier files."""
    source = ROOT / "sources" / "cslib-frontier"
    target = ROOT / "frontier"
    target.mkdir(parents=True, exist_ok=True)
    (target / "LICENSE").write_bytes((source / "LICENSE").read_bytes())
    pending = [
        module
        for path in (ROOT.parent / "Knowing").glob("*.lean")
        for module in IMPORT.findall(path.read_text(encoding="utf-8"))
    ]
    seen = set()
    while pending:
        module = pending.pop()
        if module in seen or not module.startswith("CslibFrontier."):
            continue
        seen.add(module)
        path = Path(*module.split(".")).with_suffix(".lean")
        text = (source / path).read_text(encoding="utf-8")
        if module.endswith(".SetFamily.RaoEncodingStep"):
            text = text.replace(
                "public import CslibFrontier.Init\n",
                "public import CslibFrontier.Init\nimport Mathlib.Algebra.Order.Field.Basic\n",
            )
        out = target / path
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        pending.extend(IMPORT.findall(text))
    print(f"Prepared {len(seen)} Cslib Frontier modules")


def main() -> None:
    """Copy just the required closure, preserving upstream module names."""
    prepare_frontier()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / "LICENSE").write_bytes((UPSTREAM / "LICENSE").read_bytes())
    pending = [BASE + ".BitChunkList", BASE + ".PvsNP"]
    seen = set()
    while pending:
        module = pending.pop()
        if module in seen or not module.startswith("PaperLib."):
            continue
        seen.add(module)
        path = Path(*module.split(".")).with_suffix(".lean")
        text = codec_only(module, (UPSTREAM / path).read_text(encoding="utf-8"))
        target = OUTPUT / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        pending.extend(IMPORT.findall(text))
    print(f"Prepared {len(seen)} PaperLib modules")


if __name__ == "__main__":
    main()
