import pytest

from expense_tracker.storage import CSVStorage, MemoryStorage
from expense_tracker.tracker import ExpenseNotFoundError, ExpenseTracker


# A FIXTURE is reusable setup. Any test that has a parameter named `tracker`
# automatically receives a fresh tracker with 4 expenses.
@pytest.fixture
def tracker():
    t = ExpenseTracker(MemoryStorage())
    t.add(200, "food", "lunch", "2026-12-01")
    t.add(100, "travel", "auto", "2026-12-02")
    t.add(300, "food", "dinner", "2026-12-15")
    t.add(500, "bills", "phone", "2026-11-28")
    return t


def test_add_gives_incrementing_ids(tracker):
    assert [e.id for e in tracker.list()] == [4, 1, 2, 3]   # sorted by date
    assert len(tracker) == 4


def test_quick_add(tracker):
    e = tracker.quick_add("75 snacks samosa on 2026-12-03")
    assert (e.amount, e.category, e.description, e.date) == (75.0, "snacks", "samosa", "2026-12-03")


def test_quick_add_bad_sentence(tracker):
    with pytest.raises(ValueError):
        tracker.quick_add("i spent money")


def test_delete(tracker):
    tracker.delete(2)
    assert 2 not in tracker
    with pytest.raises(ExpenseNotFoundError):
        tracker.delete(2)


def test_filters(tracker):
    assert [e.description for e in tracker.list(category="food")] == ["lunch", "dinner"]
    assert len(tracker.list(month="2026-11")) == 1


def test_monthly_summary(tracker):
    s = tracker.monthly_summary("2026-12")
    assert s == {
        "month": "2026-12", "total": 600.0, "count": 3,
        "by_category": {"food": 500.0, "travel": 100.0},
    }
    assert list(s["by_category"]) == ["food", "travel"]      # biggest first


def test_monthly_summary_bad_month(tracker):
    with pytest.raises(ValueError):
        tracker.monthly_summary("Dec 2026")


def test_csv_storage_persists(tmp_path):
    # tmp_path is a BUILT-IN pytest fixture: a fresh temporary folder per test.
    path = tmp_path / "expenses.csv"
    t1 = ExpenseTracker(CSVStorage(path))
    t1.add(42, "food", "biryani", "2026-12-12")

    t2 = ExpenseTracker(CSVStorage(path))     # simulate restarting the program
    assert len(t2) == 1
    assert t2.get(1).description == "biryani"


def test_csv_missing_file_is_empty(tmp_path):
    assert ExpenseTracker(CSVStorage(tmp_path / "nope.csv")).list() == []
