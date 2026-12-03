"""json-formatter: JSON pretty-print, minify and validate CLI."""

from .formatter import JsonFormatError, format_json, parse_json, validate_json

__all__ = ["JsonFormatError", "format_json", "parse_json", "validate_json"]

__version__ = "1.0.0"
