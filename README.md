# json-formatter

A small zero-dependency Python CLI that pretty-prints, minifies and validates JSON.

## Install

```bash
pip install .
```

This installs the `json-formatter` command. It also works straight from a
checkout with no install step:

```bash
python -m json_formatter.cli data.json
```

Requires Python 3.9+.

## Usage

```bash
# Pretty-print a file (default indent is 2 spaces)
json-formatter data.json

# Pretty-print from stdin
cat data.json | json-formatter

# Minify
json-formatter --minify data.json

# Sort object keys alphabetically
json-formatter --sort-keys data.json

# Custom indent
json-formatter --indent 4 data.json

# Keep non-ASCII characters as-is instead of \uXXXX escapes
json-formatter --no-ensure-ascii data.json

# Write to a file instead of stdout
json-formatter -o formatted.json data.json

# Only check validity, print nothing else
json-formatter --validate data.json
# -> "Valid JSON" and exit 0, or an error and exit 1
```

## Invalid JSON

A parse error reports the exact line and column and points at the
offending spot:

```text
$ echo '{"a": }' | json-formatter
json-formatter: Invalid JSON at line 1, column 7: Expecting value
  {"a": }
        ^
```

Exit codes: `0` success, `1` invalid JSON or an I/O error, `2` bad
command-line usage.

## Library use

```python
from json_formatter import format_json, validate_json

print(format_json('{"b":1,"a":2}', sort_keys=True))
# {
#   "a": 2,
#   "b": 1
# }

valid, error = validate_json('{"a": }')
print(valid, error)  # False, Invalid JSON at line 1, column 7: ...
```

## Tests

```bash
python -m pytest
```

## License

MIT — see [LICENSE](LICENSE).
