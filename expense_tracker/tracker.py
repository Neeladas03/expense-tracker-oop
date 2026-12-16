"""
tracker.py — the ExpenseTracker class: all the BUSINESS LOGIC.

It doesn't print anything and doesn't read input().
That makes it easy to test and easy to reuse later (e.g. behind a FastAPI in Phase 2).
"""

from collections import defaultdict

from .models import Expense
from .storage import BaseStorage
from .validators import is_valid_month, parse_quick_add


class ExpenseNotFoundError(LookupError):
    pass


class ExpenseTracker:
    def __init__(self, storage: BaseStorage):
        # COMPOSITION: a tracker HAS A storage (instead of IS A storage).
        self.storage = storage
        self.expenses: list[Expense] = storage.load()

    # ---------- private helpers ----------
    def _next_id(self) -> int:
        return max((e.id for e in self.expenses if e.id is not None), default=0) + 1

    def _persist(self) -> None:
        self.storage.save(self.expenses)

    # ---------- CRUD ----------
    def add(self, amount, category, description="", expense_date=None) -> Expense:
        expense = Expense(amount, category, description, expense_date, expense_id=self._next_id())
        self.expenses.append(expense)
        self._persist()
        return expense

    def quick_add(self, sentence: str) -> Expense:
        """'250 food lunch on 2026-12-10' -> Expense. Uses regex named groups."""
        fields = parse_quick_add(sentence)
        if fields is None:
            raise ValueError(
                "Couldn't understand that. Try: '250 food lunch with team on 2026-12-10'"
            )
        return self.add(fields["amount"], fields["category"], fields["description"], fields["date"])

    def get(self, expense_id: int) -> Expense:
        for expense in self.expenses:
            if expense.id == expense_id:
                return expense
        raise ExpenseNotFoundError(f"No expense with id {expense_id}")

    def delete(self, expense_id: int) -> Expense:
        expense = self.get(expense_id)          # raises if missing
        self.expenses.remove(expense)
        self._persist()
        return expense

    def list(self, category=None, month=None) -> list[Expense]:
        result = self.expenses
        if category:
            result = [e for e in result if e.category == category.lower()]
        if month:
            result = [e for e in result if e.month == month]
        return sorted(result, key=lambda e: (e.date, e.id))

    # ---------- reports ----------
    def total(self, month=None) -> float:
        return round(sum(e.amount for e in self.list(month=month)), 2)

    def monthly_summary(self, month: str) -> dict:
        """
        Returns:
            {"month": "2026-12", "total": 1234.5, "count": 7,
             "by_category": {"food": 800.0, "travel": 434.5}}
        """
        if not is_valid_month(month):
            raise ValueError(f"Invalid month {month!r} — use YYYY-MM")

        by_category = defaultdict(float)        # missing keys start at 0.0 automatically
        items = self.list(month=month)
        for e in items:
            by_category[e.category] += e.amount

        # sort categories from biggest spend to smallest
        ordered = dict(sorted(by_category.items(), key=lambda kv: kv[1], reverse=True))
        return {
            "month": month,
            "total": round(sum(ordered.values()), 2),
            "count": len(items),
            "by_category": {k: round(v, 2) for k, v in ordered.items()},
        }

    # ---------- dunder methods so the tracker feels like a Python collection ----------
    def __len__(self):
        return len(self.expenses)               # len(tracker)

    def __iter__(self):
        return iter(self.list())                # for expense in tracker: ...

    def __contains__(self, expense_id):
        return any(e.id == expense_id for e in self.expenses)   # 3 in tracker
