"""Fill short answers from matched arrangements on a fresh passage and question."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai.training.inquiries.respond.forms import observe
from ai.training.inquiries.respond.place import Inventory, propose

if TYPE_CHECKING:
    from ai.training.inquiries.data import Prompt, Words
    from ai.training.inquiries.respond.forms import Record


class Reader:
    """Store training observations for repeated use."""

    def __init__(self, record: Record | None = None) -> None:
        """Reconstruct from the visible training examples unless already supplied."""
        self.inventory = Inventory(record or observe())

    def predict(self, prompt: Prompt) -> dict[str, Words]:
        """Return a short answer for each method."""
        return propose(self.inventory, prompt)
