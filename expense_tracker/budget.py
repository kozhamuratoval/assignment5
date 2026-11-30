"""Budget status check (Assignment 06 feature).

Three layers, kept separate on purpose:
  validate_budget_input()  -> raw user input to clean numbers (or ValueError)
  check_budget()           -> pure rule: percent used, remaining, status
  format_budget()          -> text shown to the user
"""
import re
from dataclasses import dataclass

from .models import CATEGORIES

MAX_AMOUNT = 1_000_000
WARNING_RATIO = 0.8
# Plain decimal only: digits, optional point, at most 2 decimals.
# Rejects nan, inf, 1e3, 1_000, -1, 0x10 (review findings R6-1, R6-2).
AMOUNT_RE = re.compile(r"[0-9]{1,7}(\.[0-9]{1,2})?")
SPENT_ERROR = "spent must be a number >= 0 with at most 2 decimals"
LIMIT_ERROR = "limit must be a number > 0 with at most 2 decimals"


def _parse_amount(raw, message):
    text = str(raw).strip()
    if not AMOUNT_RE.fullmatch(text):
        raise ValueError(message)
    return float(text)


@dataclass(frozen=True)
class BudgetResult:
    category: str
    spent: float
    limit: float
    percent_used: float
    remaining: float
    status: str  # "OK" | "WARNING" | "OVER"


def validate_budget_input(category, spent, limit):
    category = str(category).strip().lower()
    if category not in CATEGORIES:
        raise ValueError(f"unknown category: {category}")
    spent = _parse_amount(spent, SPENT_ERROR)
    limit = _parse_amount(limit, LIMIT_ERROR)
    if limit <= 0:
        raise ValueError(LIMIT_ERROR)
    if spent > MAX_AMOUNT or limit > MAX_AMOUNT:
        raise ValueError(f"value too large (max {MAX_AMOUNT})")
    return category, spent, limit


def check_budget(category, spent, limit):
    ratio = spent / limit
    if ratio < WARNING_RATIO:
        status = "OK"
    elif ratio <= 1:
        status = "WARNING"
    else:
        status = "OVER"
    return BudgetResult(
        category=category,
        spent=spent,
        limit=limit,
        percent_used=round(ratio * 100, 1),
        remaining=round(limit - spent, 2),
        status=status,
    )


def format_budget(r):
    return (f"{r.category}: {r.percent_used:.1f}% used, "
            f"{r.remaining:.2f} remaining - {r.status}")
