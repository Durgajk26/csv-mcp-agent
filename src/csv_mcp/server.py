"""
CSV MCP Server
--------------
An MCP server that lets AI assistants load, inspect,
filter, and summarise CSV files using pandas.

Author: Durga [your surname]
"""

import pandas as pd
from mcp.server.fastmcp import FastMCP

# FastMCP is the framework that handles all the MCP protocol details for us.
# We just give it a name — this is what appears when an AI lists available tools.
mcp = FastMCP("csv-mcp-server")

# We keep loaded DataFrames in memory here so you don't have to reload
# the file on every single tool call.
_dataframes: dict[str, pd.DataFrame] = {}


# ── TOOL 1 ──────────────────────────────────────────────────────────────────
@mcp.tool()
def load_csv(file_path: str) -> str:
    """
    Load a CSV file into memory so other tools can use it.
    Returns the shape (rows x columns) and column names.
    """
    try:
        df = pd.read_csv(file_path)
        _dataframes[file_path] = df
        cols = ", ".join(df.columns.tolist())
        return (
            f"✅ Loaded '{file_path}'\n"
            f"   Shape: {df.shape[0]} rows × {df.shape[1]} columns\n"
            f"   Columns: {cols}"
        )
    except FileNotFoundError:
        return f"❌ File not found: {file_path}"
    except Exception as e:
        return f"❌ Error loading file: {e}"


# ── TOOL 2 ──────────────────────────────────────────────────────────────────
@mcp.tool()
def get_summary(file_path: str) -> str:
    """
    Return descriptive statistics for a loaded CSV file.
    Shows count, mean, min, max, std for numeric columns.
    """
    if file_path not in _dataframes:
        return f"❌ File not loaded. Call load_csv('{file_path}') first."

    df = _dataframes[file_path]
    summary = df.describe(include="all").round(2).to_string()
    return f"📊 Summary statistics for '{file_path}':\n\n{summary}"


# ── TOOL 3 ──────────────────────────────────────────────────────────────────
@mcp.tool()
def get_columns(file_path: str) -> str:
    """
    List all column names and their data types for a loaded CSV file.
    """
    if file_path not in _dataframes:
        return f"❌ File not loaded. Call load_csv('{file_path}') first."

    df = _dataframes[file_path]
    col_info = "\n".join(
        f"  {col}: {dtype}" for col, dtype in df.dtypes.items()
    )
    return f"📋 Columns in '{file_path}':\n{col_info}"


# ── TOOL 4 ──────────────────────────────────────────────────────────────────
@mcp.tool()
def get_head(file_path: str, n: int = 5) -> str:
    """
    Return the first N rows of a loaded CSV file (default: 5).
    """
    if file_path not in _dataframes:
        return f"❌ File not loaded. Call load_csv('{file_path}') first."

    df = _dataframes[file_path]
    return f"🔍 First {n} rows of '{file_path}':\n\n{df.head(n).to_string()}"


# ── TOOL 5 ──────────────────────────────────────────────────────────────────
@mcp.tool()
def filter_rows(file_path: str, column: str, operator: str, value: str) -> str:
    """
    Filter rows in a loaded CSV file.

    Parameters:
        file_path: path to the already-loaded CSV
        column:    name of the column to filter on
        operator:  one of: '>', '<', '>=', '<=', '==', '!='
        value:     the value to compare against (as a string — we'll convert it)

    Example: filter_rows("data.csv", "price", ">", "100")
    """
    if file_path not in _dataframes:
        return f"❌ File not loaded. Call load_csv('{file_path}') first."

    df = _dataframes[file_path]

    if column not in df.columns:
        return f"❌ Column '{column}' not found. Available: {', '.join(df.columns)}"

    # Try to convert value to a number; if it fails, keep it as a string
    try:
        typed_value: float | str = float(value)
    except ValueError:
        typed_value = value

    ops = {
        ">":  df[column] > typed_value,
        "<":  df[column] < typed_value,
        ">=": df[column] >= typed_value,
        "<=": df[column] <= typed_value,
        "==": df[column] == typed_value,
        "!=": df[column] != typed_value,
    }

    if operator not in ops:
        return f"❌ Unknown operator '{operator}'. Use one of: >, <, >=, <=, ==, !="

    filtered = df[ops[operator]]
    return (
        f"✅ Filter: {column} {operator} {value}\n"
        f"   {len(filtered)} rows matched (out of {len(df)})\n\n"
        f"{filtered.head(20).to_string()}"
    )


# ── TOOL 6 ──────────────────────────────────────────────────────────────────
@mcp.tool()
def get_value_counts(file_path: str, column: str) -> str:
    """
    Count how many times each unique value appears in a column.
    Useful for categorical columns like 'neighbourhood', 'room_type', etc.
    """
    if file_path not in _dataframes:
        return f"❌ File not loaded. Call load_csv('{file_path}') first."

    df = _dataframes[file_path]

    if column not in df.columns:
        return f"❌ Column '{column}' not found. Available: {', '.join(df.columns)}"

    counts = df[column].value_counts().head(20).to_string()
    return f"📊 Value counts for '{column}':\n\n{counts}"


import click

@click.group()
def cli():
    """CSV MCP Server — lets AI assistants analyse CSV files."""
    pass

@cli.command()
def stdio():
    """Run the server using stdio transport (for local AI tools)."""
    click.echo("🚀 Starting CSV MCP Server (stdio)...")
    mcp.run(transport="stdio")

@cli.command()
def info():
    """Show available tools in this server."""
    click.echo("\n📦 CSV MCP Server v0.1.0")
    click.echo("─" * 40)
    tools = [
        ("load_csv",          "Load a CSV file into memory"),
        ("get_summary",       "Descriptive statistics"),
        ("get_columns",       "List columns and data types"),
        ("get_head",          "Preview first N rows"),
        ("filter_rows",       "Filter rows by condition"),
        ("get_value_counts",  "Count unique values in a column"),
    ]
    for name, desc in tools:
        click.echo(f"  ✅ {name:<22} {desc}")
    click.echo()

if __name__ == "__main__":
    cli()