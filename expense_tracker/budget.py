"""Budget status check (Assignment 06 feature).

Three layers, kept separate on purpose:
  validate_budget_input()  -> raw user input to clean numbers (or ValueError)
  check_budget()           -> pure rule: percent used, remaining, status
  format_budget()          -> text shown to the user
"""
from dataclasses import dataclass

from .models import CATEGORIES

MAX_AMOUNT = 1_000_000
WARNING_RATIO = 0.8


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
    try:
        spent = float(spent)
    except ValueError:
        raise ValueError("spent must be a number >= 0") from None
    if spent < 0:
        raise ValueError("spent must be a number >= 0")
    try:
        limit = float(limit)
    except ValueError:
        raise ValueError("limit must be a number > 0") from None
    if limit <= 0:
        raise ValueError("limit must be a number > 0")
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
