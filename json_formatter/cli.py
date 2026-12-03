"""Command-line interface for json-formatter.

Usage:
    json-formatter [FILE] [--minify] [--sort-keys] [--indent N]
                   [--output FILE] [--validate]
    cat data.json | json-formatter

Reads a JSON document from FILE (or stdin when no file is given) and
writes the formatted document to stdout (or --output). Exits 1 with a
clear line/column error when the input is not valid JSON.
"""

import argparse
import sys

from .formatter import JsonFormatError, format_json, validate_json

__all__ = ["main"]


def build_parser():
    parser = argparse.ArgumentParser(
        prog="json-formatter",
        description="Pretty-print, minify or validate a JSON document.",
    )
    parser.add_argument(
        "input", nargs="?", type=argparse.FileType("r", encoding="utf-8"),
        default=sys.stdin,
        help="JSON file to read (default: stdin)",
    )
    parser.add_argument(
        "-o", "--output", type=argparse.FileType("w", encoding="utf-8"),
        default=sys.stdout,
        help="Write the result to FILE instead of stdout",
    )
    parser.add_argument(
        "--minify", action="store_true",
        help="Remove all insignificant whitespace (compact output)",
    )
    parser.add_argument(
        "--sort-keys", action="store_true",
        help="Sort object keys alphabetically",
    )
    parser.add_argument(
        "--indent", type=int, default=2,
        help="Spaces per indent level when pretty-printing (default: 2)",
    )
    parser.add_argument(
        "--no-ensure-ascii", action="store_true",
        help="Keep non-ASCII characters as-is instead of \\uXXXX escapes",
    )
    parser.add_argument(
        "--validate", action="store_true",
        help="Only check that the input is valid JSON, print no output",
    )
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        text = args.input.read()
    except OSError as error:
        print("json-formatter: cannot read input: %s" % error, file=sys.stderr)
        return 1
    except UnicodeDecodeError as error:
        print("json-formatter: input is not valid UTF-8: %s" % error,
              file=sys.stderr)
        return 1

    if args.validate:
        valid, error = validate_json(text)
        if valid:
            print("Valid JSON")
            return 0
        print("json-formatter: %s" % error, file=sys.stderr)
        return 1

    try:
        result = format_json(
            text,
            indent=args.indent,
            sort_keys=args.sort_keys,
            minify=args.minify,
            ensure_ascii=not args.no_ensure_ascii,
        )
    except JsonFormatError as error:
        print("json-formatter: %s" % error, file=sys.stderr)
        return 1
    except ValueError as error:
        parser.error(str(error))
        return 2

    try:
        args.output.write(result)
    except OSError as error:
        print("json-formatter: cannot write output: %s" % error,
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
