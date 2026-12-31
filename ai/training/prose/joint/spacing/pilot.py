"""Use an empty set of strong literal overrides on the small rehearsal."""

from __future__ import annotations

from ai.training.prose.joint.run import folder
from ai.training.prose.joint.spacing import extend, run


def rehearse() -> None:
    """Rebuild the positions and both score tables with the original decisions."""
    empty = folder(pilot=True) / "empty"
    empty.touch()
    if empty.stat().st_size:
        raise ValueError("The pilot literal control must contain no overrides")
    for action in (run.run, extend.run):
        action("write", "dev", pilot=True)
        action("report", "dev", pilot=True)


if __name__ == "__main__":
    rehearse()
