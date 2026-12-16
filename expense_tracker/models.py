"""
models.py — the Expense class: ONE expense = ONE object.

A class is a blueprint. An object (instance) is one thing built from it.
    class Expense      -> the blueprint ("every expense has amount, category, ...")
    Expense(250, ...)  -> one real expense living in memory
"""

from datetime import date

from .validators import is_valid_amount, is_valid_category, is_valid_date


class InvalidExpenseError(ValueError):
    """Our own exception type. Inherits from ValueError, so `except ValueError` also catches it."""


class Expense:
    # Class attribute: shared by ALL Expense objects (not per-object)
    CSV_FIELDS = ["id", "date", "amount", "category", "description"]

    def __init__(self, amount, category, description="", expense_date=None, expense_id=None):
        """
        __init__ is the *constructor*: it runs automatically when you write Expense(...).
        `self` is the object being built. self.amount = ... stores data ON that object.
        """
        expense_date = expense_date or date.today().isoformat()

        # Validate BEFORE storing — an Expense object can never hold bad data.
        if not is_valid_amount(str(amount)):
            raise InvalidExpenseError(f"Invalid amount: {amount!r} (use 250 or 250.50)")
        if not is_valid_category(str(category).lower()):
            raise InvalidExpenseError(f"Invalid category: {category!r} (letters/dashes, 2-20 chars)")
        if not is_valid_date(str(expense_date)):
            raise InvalidExpenseError(f"Invalid date: {expense_date!r} (use YYYY-MM-DD)")

        self.id = expense_id                 # None until storage gives it an id
        self.amount = round(float(amount), 2)
        self.category = str(category).lower()
        self.description = description.strip()
        self.date = expense_date

    # ---- properties: methods you read like attributes (no brackets) ----
    @property
    def month(self) -> str:
        """'2026-12-10' -> '2026-12'. Use: expense.month  (not expense.month())"""
        return self.date[:7]

    # ---- conversion helpers ----
    def to_dict(self) -> dict:
        """Object -> plain dict (what csv.DictWriter wants)."""
        return {
            "id": self.id,
            "date": self.date,
            "amount": f"{self.amount:.2f}",
            "category": self.category,
            "description": self.description,
        }

    @classmethod
    def from_dict(cls, row: dict) -> "Expense":
        """
        dict -> object. A @classmethod receives the CLASS (cls) instead of an object.
        It's the standard way to write an "alternative constructor".
        """
        return cls(
            amount=row["amount"],
            category=row["category"],
            description=row.get("description", ""),
            expense_date=row["date"],
            expense_id=int(row["id"]) if row.get("id") not in (None, "") else None,
        )

    # ---- dunder ("double underscore") methods: hook into Python's built-ins ----
    def __str__(self) -> str:
        """Called by print(expense) and str(expense) — friendly for humans."""
        return f"#{self.id:<4} {self.date}  ₹{self.amount:>10,.2f}  {self.category:<12} {self.description}"

    def __repr__(self) -> str:
        """Called in the REPL / debugger — precise for developers."""
        return (f"Expense(amount={self.amount}, category={self.category!r}, "
                f"description={self.description!r}, expense_date={self.date!r}, expense_id={self.id})")

    def __eq__(self, other) -> bool:
        """Makes `expense_a == expense_b` compare VALUES instead of memory addresses."""
        if not isinstance(other, Expense):
            return NotImplemented
        return self.to_dict() == other.to_dict()
