"""
validators.py — every regular expression (regex) used in the project lives here.

Keeping all patterns in one file means:
  * you can test them in one place
  * the rest of the code reads like English: is_valid_date(text)
"""

import re

# ---------------------------------------------------------------------------
# Compiled patterns
# re.compile() turns a pattern string into a reusable Pattern object.
# The r"..." prefix makes it a *raw string*, so "\d" stays as backslash + d
# instead of Python trying to treat "\d" as an escape sequence.
# ---------------------------------------------------------------------------

# 2026-12-16  ->  4 digits, dash, 2 digits, dash, 2 digits
DATE_PATTERN = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")

# 250   250.5   250.50   (no negatives, at most 2 decimal places)
AMOUNT_PATTERN = re.compile(r"^\d+(\.\d{1,2})?$")

# food   travel   bills   online-shopping   (letters, optional dashes, 2-20 chars)
CATEGORY_PATTERN = re.compile(r"^[a-z][a-z-]{1,19}$")

# 2026-12   (used for monthly summaries)
MONTH_PATTERN = re.compile(r"^(\d{4})-(0[1-9]|1[0-2])$")

# "Quick add" sentence, e.g.  "250 food lunch with team on 2026-12-10"
#   (?P<name>...) is a *named group* — we can read it back as match["name"].
QUICK_ADD_PATTERN = re.compile(
    r"""
    ^\s*
    (?:rs\.?|₹)?\s*                 # optional currency prefix: rs, rs., ₹
    (?P<amount>\d+(?:\.\d{1,2})?)  # amount
    \s+
    (?P<category>[a-zA-Z-]+)       # one-word category
    (?:\s+(?P<description>.*?))?   # optional description (lazy: as short as possible)
    (?:\s+on\s+(?P<date>\d{4}-\d{2}-\d{2}))?  # optional "on YYYY-MM-DD"
    \s*$
    """,
    re.VERBOSE | re.IGNORECASE,   # VERBOSE lets us write comments inside the pattern
)


def is_valid_date(text: str) -> bool:
    """True if text looks like YYYY-MM-DD *and* month/day are in range."""
    match = DATE_PATTERN.match(text)
    if not match:
        return False
    year, month, day = (int(part) for part in match.groups())
    # Regex checks the SHAPE; simple maths checks the VALUES.
    return 1 <= month <= 12 and 1 <= day <= 31 and year >= 1900


def is_valid_amount(text: str) -> bool:
    return bool(AMOUNT_PATTERN.match(text))


def is_valid_category(text: str) -> bool:
    return bool(CATEGORY_PATTERN.match(text))


def is_valid_month(text: str) -> bool:
    return bool(MONTH_PATTERN.match(text))


def parse_quick_add(sentence: str) -> dict | None:
    """
    Turn a free-text sentence into a dict of expense fields.

    >>> parse_quick_add("250 food lunch on 2026-12-10")
    {'amount': '250', 'category': 'food', 'description': 'lunch', 'date': '2026-12-10'}

    Returns None if the sentence doesn't match.
    """
    match = QUICK_ADD_PATTERN.match(sentence)
    if not match:
        return None
    data = match.groupdict()                     # {'amount': ..., 'category': ..., ...}
    data["category"] = data["category"].lower()
    data["description"] = (data["description"] or "").strip()
    return data


def find_amounts(text: str) -> list[float]:
    """Pull every money-looking number out of any text (e.g. a pasted bank SMS)."""
    # findall returns a list of every non-overlapping match
    return [float(x) for x in re.findall(r"(?:rs\.?|inr|₹)\s*(\d+(?:\.\d{1,2})?)", text, re.IGNORECASE)]
