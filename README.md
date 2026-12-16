# 💸 Expense Tracker (OOP edition)

A command-line expense tracker written in Python — version 2 of my [Expense Tracker](https://github.com/Neeladas03/expense-tracker), refactored into **classes** and validated with **regular expressions**.

Built in Week 5 of my AI Engineering roadmap (topics: OOP, regex, virtual environments, pytest).

## Features
- Add, list, filter and delete expenses (saved to `expenses.csv`)
- **Quick add** from a plain sentence, parsed with regex: `"250 food lunch on 2026-12-10"`
- Monthly summary with per-category totals, percentages and a text bar chart
- Input validation (amount, date, category, month) with clear error messages
- 40 pytest tests, including an end-to-end CLI test

## Demo
```text
$ python main.py quick "₹1499 bills airtel broadband on 2026-12-05"
✅ Added: #3    2026-12-05  ₹  1,499.00  bills        airtel broadband

$ python main.py summary 2026-12
📊 Summary for 2026-12  —  3 expenses
--------------------------------------------
bills          ₹  1,499.00   80.2% ████████████████
food           ₹    250.00   13.4% ██
travel         ₹    120.00    6.4% █
--------------------------------------------
TOTAL          ₹  1,869.00
```

## Setup
```bash
git clone https://github.com/Neeladas03/expense-tracker-oop.git
cd expense-tracker-oop
python -m venv .venv
# Windows:   .venv\Scripts\activate
# Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Usage
```bash
python main.py add 250 food --desc "Lunch" --date 2026-12-10
python main.py quick "120 travel auto to office on 2026-12-11"
python main.py list
python main.py list --category food --month 2026-12
python main.py delete 3
python main.py summary 2026-12
python main.py --help
```

## Run the tests
```bash
pytest -v
```

## Project structure
```text
expense-tracker-oop/
├── main.py                  # entry point
├── expense_tracker/
│   ├── validators.py        # every regex pattern + validation helpers
│   ├── models.py            # Expense class (one expense = one object)
│   ├── storage.py           # BaseStorage (abstract) → CSVStorage, MemoryStorage
│   ├── tracker.py           # ExpenseTracker: add / delete / list / summary
│   └── cli.py               # argparse + printing (the only file that talks to the user)
└── tests/                   # pytest tests for every layer
```

## Design decisions
| Decision | Why |
|---|---|
| `Expense` validates itself in `__init__` | An invalid expense can never exist in memory |
| `BaseStorage` abstract class with two children | The tracker works with CSV in real life and with RAM in tests (polymorphism) |
| Tracker never prints | Business logic is testable and reusable (e.g. behind an API in Phase 2) |
| All regex in `validators.py` | One place to read, test and fix patterns |

## What I learned
- Classes, objects, `__init__`, `self`, `@property`, `@classmethod`, dunder methods (`__str__`, `__repr__`, `__eq__`, `__len__`, `__iter__`, `__contains__`)
- Inheritance and abstract base classes; composition ("has a") vs inheritance ("is a")
- Regex: anchors, character classes, quantifiers, groups, named groups, `re.VERBOSE`
- Virtual environments and `requirements.txt`
- pytest fixtures (`tmp_path`, `capsys`, custom fixtures) and `parametrize`
