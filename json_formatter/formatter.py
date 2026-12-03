"""Core JSON formatting: pretty-print, minify and validate.

Only the standard library is used. Invalid JSON is reported with the
line and column from the parser, plus a short pointer to the offending
spot, so the error is useful on the command line.
"""

import json

__all__ = ["JsonFormatError", "format_json", "parse_json", "validate_json"]


class JsonFormatError(ValueError):
    """Raised when the input is not valid JSON.

    Attributes:
        line: 1-based line number of the error (0 when unknown).
        col: 1-based column number of the error (0 when unknown).
    """

    def __init__(self, message, line=0, col=0):
        super().__init__(message)
        self.line = line
        self.col = col


def _error_message(text, error):
    """Build a readable message for a json.JSONDecodeError."""
    line = error.lineno
    col = error.colno
    lines = text.splitlines()
    pointer = ""
    if 1 <= line <= len(lines):
        pointer = "\n  " + lines[line - 1] + "\n  " + " " * (col - 1) + "^"
    return (
        "Invalid JSON at line %d, column %d: %s%s"
        % (line, col, error.msg, pointer)
    )


def parse_json(text):
    """Parse *text* as JSON.

    Returns the parsed value. Raises JsonFormatError with line/column
    details when the input is not valid JSON.
    """
    try:
        return json.loads(text)
    except json.JSONDecodeError as error:
        raise JsonFormatError(
            _error_message(text, error),
            line=error.lineno,
            col=error.colno,
        ) from error


def format_json(text, indent=2, sort_keys=False, minify=False,
                ensure_ascii=True):
    """Format *text* (a JSON document) and return the formatted string.

    - Pretty-print by default (indent=2, trailing newline added).
    - minify=True removes all insignificant whitespace instead.
    - sort_keys=True sorts object keys alphabetically.
    - indent controls the pretty-print indent (ignored when minify=True).
    - ensure_ascii=False keeps non-ASCII characters as-is instead of
      escaping them as \\uXXXX.

    Raises JsonFormatError when the input is not valid JSON, and
    ValueError when indent is not a positive integer.
    """
    if minify:
        separators = (",", ":")
        indent_value = None
    else:
        if not isinstance(indent, int) or isinstance(indent, bool) \
                or indent < 1:
            raise ValueError("indent must be a positive integer, got %r"
                             % (indent,))
        separators = (",", ": ")
        indent_value = indent

    value = parse_json(text)
    return json.dumps(value, indent=indent_value, sort_keys=sort_keys,
                      separators=separators, ensure_ascii=ensure_ascii) + "\n"


def validate_json(text):
    """Validate *text* as JSON.

    Returns (True, None) when valid, or (False, JsonFormatError) when
    invalid. Never raises for invalid input.
    """
    try:
        parse_json(text)
    except JsonFormatError as error:
        return False, error
    return True, None
