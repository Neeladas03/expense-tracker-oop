import pytest

from expense_tracker.validators import (
    find_amounts,
    is_valid_amount,
    is_valid_category,
    is_valid_date,
    is_valid_month,
    parse_quick_add,
)


# @pytest.mark.parametrize runs the same test with many inputs — one line per case.
@pytest.mark.parametrize("text, expected", [
    ("2026-12-16", True),
    ("2026-13-01", False),   # month 13: right shape, wrong value
    ("2026-1-5", False),     # wrong shape
    ("16-12-2026", False),
    ("", False),
])
def test_is_valid_date(text, expected):
    assert is_valid_date(text) is expected


@pytest.mark.parametrize("text, expected", [
    ("250", True), ("250.5", True), ("250.50", True),
    ("250.505", False), ("-10", False), ("abc", False), ("", False),
])
def test_is_valid_amount(text, expected):
    assert is_valid_amount(text) is expected


@pytest.mark.parametrize("text, expected", [
    ("food", True), ("online-shopping", True), ("f", False), ("food1", False), ("Food", False),
])
def test_is_valid_category(text, expected):
    assert is_valid_category(text) is expected


def test_is_valid_month():
    assert is_valid_month("2026-12")
    assert not is_valid_month("2026-13")
    assert not is_valid_month("2026-1")


def test_parse_quick_add_full():
    assert parse_quick_add("250 food lunch with team on 2026-12-10") == {
        "amount": "250", "category": "food",
        "description": "lunch with team", "date": "2026-12-10",
    }


def test_parse_quick_add_minimal_and_currency():
    data = parse_quick_add("₹99.50 Snacks")
    assert data["amount"] == "99.50"
    assert data["category"] == "snacks"
    assert data["description"] == ""
    assert data["date"] is None


def test_parse_quick_add_garbage():
    assert parse_quick_add("lunch was great") is None


def test_find_amounts_in_bank_sms():
    sms = "Rs. 450.00 debited at SWIGGY. Avl bal INR 12,000. Cashback ₹20"
    assert find_amounts(sms) == [450.0, 12.0, 20.0]  # note: "12,000" stops at the comma!
