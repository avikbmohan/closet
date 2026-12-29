"""The inventory: what is owned, how many, and where each one is right now.

An Entry is one distinct type of clothing. "Adidas black full-length socks" is
an entry with a quantity of 6; a specific jacket is an entry with a quantity of 1.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from enum import StrEnum
from pathlib import Path


class State(StrEnum):
    CLEAN = "clean"
    WEAR_AGAIN = "wear_again"  # worn, still fine to wear
    LAUNDRY = "laundry"  # hamper, washer or dryer


# What happens to a piece after one wear, by category. Anything not listed goes
# to the laundry. An entry can override this with its own `rewear` value.
REWEAR_CATEGORIES = {"jeans", "hoodie", "jacket"}


@dataclass
class Entry:
    id: str
    category: str  # "socks", "jeans", "hoodie", ...
    quantity: int
    name: str = ""
    brand: str = ""
    color: str = ""
    length: str = ""  # "quarter", "full", ...
    use: list[str] = field(default_factory=list)  # "home", "gym", "dinner", ...
    location: str = ""  # the spot it belongs in, e.g. "right wall, bin 2"
    contains: list[str] = field(default_factory=list)  # kinds in a mixed group
    rewear: bool | None = None  # None means use the category's default
    price: float | None = None
    wear_again: int = 0
    laundry: int = 0

    def __post_init__(self) -> None:
        if not self.id or not self.category:
            raise ValueError("an entry needs an id and a category")
        for name in ("quantity", "wear_again", "laundry"):
            value = getattr(self, name)
            if type(value) is not int or value < 0:
                raise ValueError(f"{self.id}: {name} must be a whole number, 0 or more")
        if self.wear_again + self.laundry > self.quantity:
            raise ValueError(f"{self.id}: more in use than the {self.quantity} owned")

    @property
    def clean(self) -> int:
        return self.quantity - self.wear_again - self.laundry

    @property
    def available(self) -> int:
        """How many could be worn today."""
        return self.clean + self.wear_again

    @property
    def goes_back_after_wear(self) -> bool:
        if self.rewear is not None:
            return self.rewear
        return self.category in REWEAR_CATEGORIES

    def count(self, state: State) -> int:
        return getattr(self, state.value)

    def move(self, source: State, target: State, count: int = 1) -> None:
        if count < 1:
            raise ValueError("count must be at least 1")
        if self.count(source) < count:
            raise ValueError(f"{self.id}: only {self.count(source)} in {source.value}")
        # Clean is whatever is left over, so only the other two are stored.
        if source is not State.CLEAN:
            setattr(self, source.value, self.count(source) - count)
        if target is not State.CLEAN:
            setattr(self, target.value, self.count(target) + count)

    def wear(self) -> State:
        """Wear one, starting with a piece already worn. Returns where it ends up."""
        source = State.WEAR_AGAIN if self.wear_again else State.CLEAN
        target = State.WEAR_AGAIN if self.goes_back_after_wear else State.LAUNDRY
        self.move(source, target)
        return target


class Inventory:
    def __init__(self, entries: list[Entry] | None = None) -> None:
        self.entries: dict[str, Entry] = {}
        for entry in entries or []:
            self.add(entry)

    def add(self, entry: Entry) -> None:
        if entry.id in self.entries:
            raise ValueError(f"duplicate id: {entry.id}")
        self.entries[entry.id] = entry

    def laundry_done(self) -> None:
        """Everything in the laundry is clean and put away."""
        for entry in self.entries.values():
            entry.laundry = 0

    @classmethod
    def load(cls, path: Path) -> Inventory:
        return cls([Entry(**item) for item in json.loads(path.read_text())["entries"]])

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        data = {"entries": [asdict(entry) for entry in self.entries.values()]}
        # Write beside the file and swap, so a crash can't leave half an inventory.
        temp = path.with_name(path.name + ".tmp")
        temp.write_text(json.dumps(data, indent=2) + "\n")
        temp.replace(path)
