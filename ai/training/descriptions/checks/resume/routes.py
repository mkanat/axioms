"""Hold the first and later rules fixed or exchange their roles."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.checks.requests import verify
from ai.training.descriptions.write.breadth.selection import methods

if TYPE_CHECKING:
    from pathlib import Path


class Route(NamedTuple):
    """Use one rule at Start and one at a nonempty beginning."""

    name: str
    initial: str
    later: str

    def paths(self, base: Path, split: str) -> tuple[Path, Path]:
        """Find the underlying sealed responses, including for combined rules."""
        folder = base / "breadth"
        return (
            folder / f"{split}.{self.initial}.blank.tsv",
            folder / f"{split}.{self.later}.prefix.tsv",
        )


def routes() -> list[Route]:
    """Exchange changed and unchanged descriptions at Start or at later cuts."""
    out = [Route(k, k, k) for k in ("shared", "repeated", "wider")]
    initial, later = methods("blank"), methods("prefix")
    a, b = initial["selected"], initial["selected_raw"]
    c, d = later["selected"], later["selected_raw"]
    out.extend(
        (
            Route("selected", a, c),
            Route("selected_raw", b, d),
            Route("raw-start", b, c),
            Route("raw-later", a, d),
            Route(a, a, a),
            Route(b, b, b),
            Route("same-raw-start", b, a),
            Route("same-raw-later", a, b),
        )
    )
    for k in ("parallel", "serial", "reopen"):
        for suffix in ("", "_raw"):
            method = k + suffix
            out.append(Route("columns-" + method, method, method))
    if len({r.name for r in out}) != len(out):
        raise ValueError("Duplicate assignment")
    return out


def bound(base: Path, split: str) -> list[Route]:
    """Confirm that each part of each assignment was fixed on the whole roster."""
    chosen = routes()
    for i, mode in enumerate(("blank", "prefix")):
        files = verify(base / "breadth" / f"{split}.{mode}.sha256")
        for item in chosen:
            if item.paths(base, split)[i].resolve() not in files:
                raise ValueError(("Missing responses", item, mode))
    return chosen


def replans(base: Path, split: str) -> dict[str, Path]:
    """Locate the independent positive controls for parallel recomputation."""
    folder = base / "direction"
    files = verify(folder / f"{split}.blank.sha256")
    expected = {
        "columns-parallel" + tag: folder / f"{split}.replan_left{tag}.blank.tsv"
        for tag in ("", "_raw")
    }
    if any(f.resolve() not in files for f in expected.values()):
        raise ValueError("Missing independent control")
    return expected
