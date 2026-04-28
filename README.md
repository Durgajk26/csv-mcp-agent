# CSV MCP Server

[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org)
[![Tests](https://img.shields.io/badge/tests-13%20passed-brightgreen.svg)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An [MCP (Model Context Protocol)](https://modelcontextprotocol.io) server that enables
AI assistants to load, inspect, filter, and analyse CSV files using pandas.

Built from scratch as a hands-on project during my MSc Data Science & AI
at Middlesex University London.

## What it does

Connects to any MCP-compatible AI tool (Claude, Cursor, etc.) and gives it
the ability to work with CSV data — no code needed from the AI's side.

## Available Tools

| Tool | Description |
|------|-------------|
| `load_csv` | Load a CSV file into memory |
| `get_summary` | Descriptive statistics (mean, std, min, max) |
| `get_columns` | List all columns and their data types |
| `get_head` | Preview first N rows |
| `filter_rows` | Filter rows by column condition (>, <, ==, etc.) |
| `get_value_counts` | Count unique values in a column |

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/csv-mcp-server.git
cd csv-mcp-server
python -m venv venv
venv\Scripts\activate      # Windows
pip install -e .
```

## Usage

```bash
# See available commands
csv-mcp-server --help

# List all tools
csv-mcp-server info

# Run the server (stdio transport for local AI tools)
csv-mcp-server stdio
```

## Running Tests

```bash
pip install pytest
pytest tests/ -v
```

13 tests covering tool behaviour, error handling, and edge cases.

## Tech Stack

- Python 3.10+
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- pandas
- click
- pytest

## License

MIT