import pytest

from expense_tracker.models import Expense, InvalidExpenseError


def test_create_expense():
    e = Expense(250, "Food", "  Lunch  ", "2026-12-10")
    assert e.amount == 250.0
    assert e.category == "food"          # lower-cased
    assert e.description == "Lunch"      # stripped
    assert e.month == "2026-12"          # property


def test_default_date_is_today():
    from datetime import date
    assert Expense(10, "food").date == date.today().isoformat()


@pytest.mark.parametrize("kwargs", [
    {"amount": "abc", "category": "food"},
    {"amount": 10, "category": "f"},
    {"amount": 10, "category": "food", "expense_date": "10-12-2026"},
])
def test_invalid_expense_raises(kwargs):
    with pytest.raises(InvalidExpenseError):
        Expense(**kwargs)


def test_dict_round_trip():
    original = Expense(99.5, "snacks", "chai", "2026-12-01", expense_id=7)
    copy = Expense.from_dict(original.to_dict())
    assert copy == original              # uses __eq__


def test_str_contains_key_info():
    text = str(Expense(1500, "bills", "wifi", "2026-12-05", expense_id=3))
    assert "#3" in text and "1,500.00" in text and "bills" in text
