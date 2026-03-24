# Bitwarden Export Deduplicator

A simple Python tool to clean up your Bitwarden JSON export by removing duplicate login entries.

## How it works

The script identifies duplicate `Login` items (type=1) by comparing the combination of:
1. Item Name
2. Username
3. Password

If a duplicate is found, the script will:
- Merge the URIs from the duplicate item into the original item.
- Keep the original item and discard the duplicate.
- Log duplicates where non-essential fields differ.

## Prerequisites

- Python 3.10+ (The project specifies `>=3.14` in `pyproject.toml` but uses standard libraries compatible with older versions)
- [uv](https://docs.astral.sh/uv/) (optional, but recommended for running the script)

## Usage

You can run the script using standard Python or via `uv`.

### Basic Usage

```bash
uv run main.py <input_export.json> <output_deduped.json>
```

Or using standard Python:

```bash
python main.py <input_export.json> <output_deduped.json>
```

### Preview Mode

To preview the duplicates without saving the output file, use the `--preview` flag:

```bash
uv run main.py <input_export.json> <output_deduped.json> --preview
```

This will print out the duplicate pairs that differ in fields outside of the core credentials so you can manually review them before performing the actual deduplication.
