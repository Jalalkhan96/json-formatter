"""Tests for json-formatter."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from json_formatter import JsonFormatError, format_json, parse_json, validate_json

# Repo root (contains the json_formatter package) so the CLI subprocess
# can import it no matter which cwd the test uses.
REPO_ROOT = str(Path(__file__).resolve().parent.parent)


def run_cli(args, stdin_text, tmp_path):
    """Run the CLI as a subprocess; returns (returncode, stdout, stderr)."""
    env = dict(os.environ)
    env["PYTHONPATH"] = REPO_ROOT + os.pathsep + env.get("PYTHONPATH", "")
    proc = subprocess.run(
        [sys.executable, "-m", "json_formatter.cli"] + args,
        input=stdin_text,
        capture_output=True,
        text=True,
        cwd=str(tmp_path),
        env=env,
    )
    return proc.returncode, proc.stdout, proc.stderr


# --- format_json: pretty-print ---

def test_pretty_print_default_indent():
    out = format_json('{"b": 1, "a": [1, 2]}')
    assert out == '{\n  "b": 1,\n  "a": [\n    1,\n    2\n  ]\n}\n'


def test_pretty_print_custom_indent():
    out = format_json('{"a": {"b": 1}}', indent=4)
    assert out == '{\n    "a": {\n        "b": 1\n    }\n}\n'


def test_pretty_print_preserves_key_order_by_default():
    out = format_json('{"z": 1, "a": 2}')
    assert out.index('"z"') < out.index('"a"')


def test_sort_keys():
    out = format_json('{"z": 1, "a": 2}', sort_keys=True)
    assert out.index('"a"') < out.index('"z"')


def test_non_ascii_escaped_by_default():
    out = format_json('{"greeting": "سلام"}')
    assert "\\u0633" in out


def test_non_ascii_kept_with_no_ensure_ascii():
    out = format_json('{"greeting": "سلام"}', ensure_ascii=False)
    assert "سلام" in out


def test_scalar_documents():
    assert format_json("42") == "42\n"
    assert format_json('"hello"') == '"hello"\n'
    assert format_json("true") == "true\n"
    assert format_json("null") == "null\n"


# --- format_json: minify ---

def test_minify_removes_whitespace():
    out = format_json('{ "a" : [ 1 , 2 ] , "b" : { "c" : 3 } }', minify=True)
    assert out == '{"a":[1,2],"b":{"c":3}}\n'


def test_minify_with_sort_keys():
    out = format_json('{"z": 1, "a": 2}', minify=True, sort_keys=True)
    assert out == '{"a":2,"z":1}\n'


def test_minify_ignores_indent():
    out = format_json('{"a": 1}', minify=True, indent=8)
    assert out == '{"a":1}\n'


# --- invalid input ---

def test_invalid_json_raises_with_line_and_column():
    with pytest.raises(JsonFormatError) as excinfo:
        format_json('{\n  "a": 1,\n  "b": \n}')
    assert excinfo.value.line == 4
    assert excinfo.value.col == 1
    assert "line 4" in str(excinfo.value)
    assert "column 1" in str(excinfo.value)


def test_invalid_json_trailing_comma():
    with pytest.raises(JsonFormatError):
        format_json('{"a": 1,}')


def test_empty_input_is_invalid():
    with pytest.raises(JsonFormatError):
        format_json("")


def test_bad_indent_rejected():
    with pytest.raises(ValueError):
        format_json('{"a": 1}', indent=0)
    with pytest.raises(ValueError):
        format_json('{"a": 1}', indent=-1)


# --- validate_json / parse_json ---

def test_validate_json_valid_and_invalid():
    valid, error = validate_json('{"a": [1, 2, 3]}')
    assert valid is True
    assert error is None
    valid, error = validate_json('{"a": }')
    assert valid is False
    assert isinstance(error, JsonFormatError)
    assert error.line == 1


def test_parse_json_returns_value():
    assert parse_json('{"a": 1}') == {"a": 1}
    assert parse_json("[1, 2]") == [1, 2]


# --- CLI (subprocess) ---

def test_cli_pretty_prints_stdin(tmp_path):
    code, out, err = run_cli([], '{"b":1,"a":2}', tmp_path)
    assert code == 0
    assert out == '{\n  "b": 1,\n  "a": 2\n}\n'
    assert err == ""


def test_cli_minify_and_sort(tmp_path):
    code, out, err = run_cli(["--minify", "--sort-keys"], '{"z":1,"a":2}', tmp_path)
    assert code == 0
    assert out == '{"a":2,"z":1}\n'


def test_cli_invalid_json_exits_1(tmp_path):
    code, out, err = run_cli([], '{"a": }', tmp_path)
    assert code == 1
    assert out == ""
    assert "line 1" in err
    assert "column" in err


def test_cli_validate_flag(tmp_path):
    code, out, err = run_cli(["--validate"], '{"a": 1}', tmp_path)
    assert code == 0
    assert out == "Valid JSON\n"
    code, out, err = run_cli(["--validate"], "not json", tmp_path)
    assert code == 1
    assert "Invalid JSON" in err


def test_cli_file_input_and_output(tmp_path):
    src = tmp_path / "in.json"
    src.write_text('{"x":  [1,2]}', encoding="utf-8")
    dest = tmp_path / "out.json"
    code, out, err = run_cli(["--indent", "4", "-o", str(dest), str(src)], "", tmp_path)
    assert code == 0
    assert dest.read_text(encoding="utf-8") == '{\n    "x": [\n        1,\n        2\n    ]\n}\n'


def test_cli_missing_file_exits_2(tmp_path):
    # argparse opens the input file itself, so a missing file is a
    # usage error (exit 2), not a formatting error (exit 1).
    code, out, err = run_cli(["no-such-file.json"], "", tmp_path)
    assert code == 2
    assert "No such file" in err
