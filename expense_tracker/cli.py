"""
cli.py — the ONLY file that talks to the user (argparse + print).

Usage examples:
    python main.py add 250 food --desc "Lunch" --date 2026-12-10
    python main.py quick "120 travel auto to office on 2026-12-11"
    python main.py list
    python main.py list --category food --month 2026-12
    python main.py delete 3
    python main.py summary 2026-12
"""

import argparse
import sys

from .models import InvalidExpenseError
from .storage import CSVStorage
from .tracker import ExpenseNotFoundError, ExpenseTracker


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="expense-tracker", description="Track your expenses from the terminal.")
    parser.add_argument("--file", default="expenses.csv", help="CSV file to use (default: expenses.csv)")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="Add an expense")
    add.add_argument("amount")
    add.add_argument("category")
    add.add_argument("--desc", default="", help="Description")
    add.add_argument("--date", default=None, help="YYYY-MM-DD (default: today)")

    quick = sub.add_parser("quick", help='Add from a sentence: "250 food lunch on 2026-12-10"')
    quick.add_argument("sentence")

    lst = sub.add_parser("list", help="List expenses")
    lst.add_argument("--category")
    lst.add_argument("--month", help="YYYY-MM")

    delete = sub.add_parser("delete", help="Delete an expense by id")
    delete.add_argument("id", type=int)

    summary = sub.add_parser("summary", help="Monthly summary")
    summary.add_argument("month", help="YYYY-MM")

    return parser


def print_summary(s: dict) -> None:
    print(f"\n📊 Summary for {s['month']}  —  {s['count']} expenses")
    print("-" * 44)
    for category, amount in s["by_category"].items():
        share = amount / s["total"] * 100 if s["total"] else 0
        bar = "█" * int(share / 5)                 # 1 block per 5%
        print(f"{category:<14} ₹{amount:>10,.2f}  {share:5.1f}% {bar}")
    print("-" * 44)
    print(f"{'TOTAL':<14} ₹{s['total']:>10,.2f}\n")


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    tracker = ExpenseTracker(CSVStorage(args.file))

    try:
        if args.command == "add":
            e = tracker.add(args.amount, args.category, args.desc, args.date)
            print(f"✅ Added: {e}")
        elif args.command == "quick":
            e = tracker.quick_add(args.sentence)
            print(f"✅ Added: {e}")
        elif args.command == "list":
            items = tracker.list(category=args.category, month=args.month)
            if not items:
                print("No expenses found.")
            for e in items:
                print(e)
        elif args.command == "delete":
            e = tracker.delete(args.id)
            print(f"🗑️  Deleted: {e}")
        elif args.command == "summary":
            print_summary(tracker.monthly_summary(args.month))
    except (InvalidExpenseError, ExpenseNotFoundError, ValueError) as err:
        print(f"❌ {err}", file=sys.stderr)
        return 1
    return 0
