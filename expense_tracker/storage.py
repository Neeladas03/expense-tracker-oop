"""
storage.py — WHERE expenses are saved. Shows INHERITANCE.

    BaseStorage            <- parent: defines WHAT every storage must do
      ├── CSVStorage       <- child: saves to a .csv file (real use)
      └── MemoryStorage    <- child: keeps a list in RAM (perfect for tests)

The ExpenseTracker only talks to "a storage". It doesn't care which one.
That idea is called POLYMORPHISM: same method names, different behaviour.
"""

import csv
from abc import ABC, abstractmethod
from pathlib import Path

from .models import Expense


class BaseStorage(ABC):
    """ABC = Abstract Base Class. You can't create BaseStorage() directly —
    only subclasses that implement every @abstractmethod."""

    @abstractmethod
    def load(self) -> list[Expense]:
        ...

    @abstractmethod
    def save(self, expenses: list[Expense]) -> None:
        ...


class MemoryStorage(BaseStorage):
    """Stores nothing on disk. Great for unit tests: fast, no files to clean up."""

    def __init__(self, expenses=None):
        self._expenses = list(expenses or [])   # leading underscore = "internal, please don't touch"

    def load(self):
        return list(self._expenses)             # return a COPY so callers can't mutate our list

    def save(self, expenses):
        self._expenses = list(expenses)


class CSVStorage(BaseStorage):
    def __init__(self, path="expenses.csv"):
        self.path = Path(path)

    def load(self):
        if not self.path.exists():
            return []                            # first run: no file yet, that's fine
        with self.path.open("r", newline="", encoding="utf-8") as f:
            return [Expense.from_dict(row) for row in csv.DictReader(f)]

    def save(self, expenses):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=Expense.CSV_FIELDS)
            writer.writeheader()
            for expense in expenses:
                writer.writerow(expense.to_dict())
