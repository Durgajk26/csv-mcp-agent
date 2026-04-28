"""
Tests for CSV MCP Server
------------------------
We use pytest — the industry standard Python testing framework.

Each function starting with `test_` is automatically discovered
and run by pytest. If it raises no errors, the test passes.

We use `tmp_path` — a pytest built-in that creates a temporary
folder that gets deleted after tests finish. This means tests
never pollute your real file system.
"""

import pandas as pd
import pytest

# Import the functions we want to test directly from our server
from csv_mcp.server import (
    load_csv,
    get_summary,
    get_columns,
    get_head,
    filter_rows,
    get_value_counts,
)


# ── FIXTURES ─────────────────────────────────────────────────────────────────
# A fixture is a reusable setup step. Instead of creating a CSV file
# in every single test, we define it once here and inject it wherever needed.

@pytest.fixture
def sample_csv(tmp_path):
    """
    Creates a small CSV file in a temp folder and returns its path.
    tmp_path is provided automatically by pytest — no setup needed.
    """
    data = pd.DataFrame({
        "name":       ["Alice", "Bob", "Charlie", "Diana", "Eve"],
        "age":        [25, 30, 22, 35, 28],
        "city":       ["London", "Manchester", "London", "Bristol", "London"],
        "salary":     [50000, 60000, 45000, 70000, 55000],
    })
    path = tmp_path / "people.csv"
    data.to_csv(path, index=False)
    return str(path)   # return as string because pandas expects a string path


# ── TESTS: load_csv ───────────────────────────────────────────────────────────

def test_load_csv_success(sample_csv):
    """Loading a valid CSV should confirm shape and column names."""
    result = load_csv(sample_csv)
    assert "5 rows" in result          # our fixture has 5 rows
    assert "4 columns" in result       # and 4 columns
    assert "✅" in result              # success emoji confirms no error

def test_load_csv_missing_file():
    """Loading a file that doesn't exist should return a clear error."""
    result = load_csv("nonexistent_file.csv")
    assert "❌" in result
    assert "not found" in result.lower()


# ── TESTS: get_columns ────────────────────────────────────────────────────────

def test_get_columns(sample_csv):
    """After loading, get_columns should list all column names."""
    load_csv(sample_csv)              # must load first
    result = get_columns(sample_csv)
    assert "name" in result
    assert "salary" in result
    assert "age" in result

def test_get_columns_without_loading():
    """Calling get_columns before load_csv should return a helpful error."""
    result = get_columns("not_loaded.csv")
    assert "❌" in result


# ── TESTS: get_head ───────────────────────────────────────────────────────────

def test_get_head_default(sample_csv):
    """get_head with default n=5 should return all 5 rows of our fixture."""
    load_csv(sample_csv)
    result = get_head(sample_csv)
    assert "Alice" in result          # first row should appear
    assert "Eve" in result            # last row should appear (only 5 total)

def test_get_head_custom_n(sample_csv):
    """get_head(n=2) should return only the first 2 rows."""
    load_csv(sample_csv)
    result = get_head(sample_csv, n=2)
    assert "Alice" in result
    assert "Bob" in result
    assert "Charlie" not in result    # 3rd row should NOT appear


# ── TESTS: filter_rows ────────────────────────────────────────────────────────

def test_filter_rows_greater_than(sample_csv):
    """Filter salary > 55000 should match Bob (60k), Diana (70k) = 2 rows."""
    load_csv(sample_csv)
    result = filter_rows(sample_csv, "salary", ">", "55000")
    assert "2 rows matched" in result
    assert "Bob" in result
    assert "Diana" in result

def test_filter_rows_equals_string(sample_csv):
    """Filter city == London should match Alice, Charlie, Eve = 3 rows."""
    load_csv(sample_csv)
    result = filter_rows(sample_csv, "city", "==", "London")
    assert "3 rows matched" in result

def test_filter_rows_bad_column(sample_csv):
    """Filtering on a column that doesn't exist should give a clear error."""
    load_csv(sample_csv)
    result = filter_rows(sample_csv, "nonexistent", ">", "0")
    assert "❌" in result

def test_filter_rows_bad_operator(sample_csv):
    """Using an invalid operator like '??' should return an error."""
    load_csv(sample_csv)
    result = filter_rows(sample_csv, "age", "??", "25")
    assert "❌" in result


# ── TESTS: get_value_counts ───────────────────────────────────────────────────

def test_get_value_counts(sample_csv):
    """London appears 3 times in city column — should show up as top result."""
    load_csv(sample_csv)
    result = get_value_counts(sample_csv, "city")
    assert "London" in result
    assert "3" in result

def test_get_value_counts_bad_column(sample_csv):
    """Bad column name should return a clear error."""
    load_csv(sample_csv)
    result = get_value_counts(sample_csv, "does_not_exist")
    assert "❌" in result


# ── TESTS: get_summary ────────────────────────────────────────────────────────

def test_get_summary(sample_csv):
    """Summary should include numeric stats for age and salary."""
    load_csv(sample_csv)
    result = get_summary(sample_csv)
    assert "salary" in result
    assert "age" in result
    # pandas describe always includes these row labels:
    assert "mean" in result
    assert "std" in result