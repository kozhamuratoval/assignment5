"""Common test suite for the Assignment 06 budget check.

The same cases (docs/a06/test-cases.csv) are run against the low-code version.
"""
import csv
from pathlib import Path

import pytest

from expense_tracker import cli

CASES = list(csv.DictReader(
    (Path(__file__).parent.parent / "docs/a06/test-cases.csv").open()))


def run_budget(case, capsys):
    try:
        cli.main(["budget", case["category"], case["spent"], case["limit"]])
    except SystemExit as exc:
        assert exc.code == 2
        return capsys.readouterr().err.strip()
    return capsys.readouterr().out.strip()


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_common_suite(case, capsys, tmp_path, monkeypatch):
    data = tmp_path / "expenses.json"
    monkeypatch.setenv("EXPENSES_FILE", str(data))
    runs = 3 if case["id"] == "TC15" else 1
    outputs = [run_budget(case, capsys) for _ in range(runs)]
    assert outputs == [case["expected"]] * runs
    assert not data.exists()  # the check never writes data


def test_non_ascii_digits_rejected(capsys):
    # Python's \d matches Arabic-Indic digits; Google Sheets' RE2 does not.
    case = {"category": "food", "spent": "٥٠", "limit": "100"}
    assert run_budget(case, capsys).startswith("error: spent")
