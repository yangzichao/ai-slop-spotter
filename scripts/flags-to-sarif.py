#!/usr/bin/env python3
"""Turn a flags JSON file into a SARIF 2.1.0 log that editors draw as squiggles.

Usage:
  python3 scripts/flags-to-sarif.py --source paper.tex --flags flags.json --out paper.sarif

Each flag's quote is located in the source file. Runs of whitespace in a quote
match any run of whitespace in the source, so a quote may wrap differently.
Exit status: 0 when every quote was found, 1 when some were not (the log still
holds the ones that were), 2 when the input cannot be used.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

TOOL_NAME = "ai-slop-spotter"
TOOL_URI = "https://github.com/yangzichao/ai-slop-spotter"
SARIF_SCHEMA = "https://json.schemastore.org/sarif-2.1.0.json"
PATTERN_COUNT = 34  # Patterns in SKILL.md, numbered 1 to 34.
STRONGEST_PATTERN_LAST = 5  # §1 to §5 earn a flag on one sighting, so they show as warnings.
QUOTE_PREVIEW_LENGTH = 60  # Characters of a missing quote to print in the report.


def fail(message: str) -> None:
    print(message, file=sys.stderr)
    sys.exit(2)


def read_text(path: Path, what: str) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        fail(f"Cannot read the {what} file {path}: {error}")
    return ""


def load_flags(path: Path) -> list[dict]:
    try:
        document = json.loads(read_text(path, "flags"))
    except json.JSONDecodeError as error:
        fail(f"Fix the JSON in {path}: {error}")
    flags = document.get("flags") if isinstance(document, dict) else None
    if not isinstance(flags, list):
        fail(f'{path} must be an object with a "flags" list')
    for number, flag in enumerate(flags, start=1):
        if not isinstance(flag, dict):
            fail(f"Flag {number} must be an object")
        for key in ("quote", "name", "fix"):
            if not isinstance(flag.get(key), str) or not flag[key].strip():
                fail(f'Flag {number} needs a non-empty "{key}" string')
        pattern = flag.get("pattern")
        if not isinstance(pattern, int) or not 1 <= pattern <= PATTERN_COUNT:
            fail(f'Flag {number} needs "pattern" as a number from 1 to {PATTERN_COUNT}')
    return flags


def quote_regex(quote: str) -> re.Pattern[str]:
    words = quote.split()
    return re.compile(r"\s+".join(re.escape(word) for word in words))


def find_quote(source: str, quote: str, search_from: int) -> re.Match[str] | None:
    # Flags arrive in source order, so look after the previous flag first, then anywhere.
    pattern = quote_regex(quote)
    return pattern.search(source, search_from) or pattern.search(source)


def utf16_length(text: str) -> int:
    # SARIF counts columns in UTF-16 code units unless the log says otherwise.
    return len(text.encode("utf-16-le")) // 2


def line_and_column(source: str, offset: int) -> tuple[int, int]:
    line = source.count("\n", 0, offset) + 1
    line_start = source.rfind("\n", 0, offset) + 1
    column = utf16_length(source[line_start:offset]) + 1
    return line, column


def build_log(source_path: Path, source: str, flags: list[dict]) -> tuple[dict, list[tuple[int, str]]]:
    rules: dict[int, dict] = {}
    results = []
    missing = []
    search_from = 0
    for number, flag in enumerate(flags, start=1):
        match = find_quote(source, flag["quote"], search_from)
        if match is None:
            missing.append((number, flag["quote"]))
            continue
        search_from = match.end()
        pattern = flag["pattern"]
        rule_id = f"ai-tell-{pattern:02d}"
        rules.setdefault(
            pattern,
            {
                "id": rule_id,
                "name": flag["name"],
                "shortDescription": {"text": f"§{pattern} {flag['name']}"},
                "helpUri": f"{TOOL_URI}#the-{PATTERN_COUNT}-patterns",
            },
        )
        start_line, start_column = line_and_column(source, match.start())
        end_line, end_column = line_and_column(source, match.end())
        results.append(
            {
                "ruleId": rule_id,
                "level": "warning" if pattern <= STRONGEST_PATTERN_LAST else "note",
                "message": {"text": f"AI tell §{pattern} {flag['name']}: {flag['fix']}"},
                "locations": [
                    {
                        "physicalLocation": {
                            "artifactLocation": {"uri": source_path.resolve().as_uri()},
                            "region": {
                                "startLine": start_line,
                                "startColumn": start_column,
                                "endLine": end_line,
                                "endColumn": end_column,
                            },
                        }
                    }
                ],
            }
        )
    log = {
        "$schema": SARIF_SCHEMA,
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": TOOL_NAME,
                        "informationUri": TOOL_URI,
                        "rules": [rules[key] for key in sorted(rules)],
                    }
                },
                "results": results,
            }
        ],
    }
    return log, missing


def main() -> None:
    parser = argparse.ArgumentParser(description="Write flags as a SARIF 2.1.0 log.")
    parser.add_argument("--source", required=True, type=Path, help="the file the flags quote")
    parser.add_argument("--flags", required=True, type=Path, help="flags JSON, see references/flags-json.md")
    parser.add_argument("--out", required=True, type=Path, help="where to write the .sarif file")
    arguments = parser.parse_args()

    source = read_text(arguments.source, "source")
    flags = load_flags(arguments.flags)
    log, missing = build_log(arguments.source, source, flags)

    try:
        arguments.out.parent.mkdir(parents=True, exist_ok=True)
        arguments.out.write_text(json.dumps(log, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except OSError as error:
        fail(f"Cannot write {arguments.out}: {error}")

    located = len(flags) - len(missing)
    print(f"Wrote {located} of {len(flags)} flags to {arguments.out}")
    for number, quote in missing:
        preview = " ".join(quote.split())[:QUOTE_PREVIEW_LENGTH]
        print(f"Not found: flag {number}: {preview}")
    sys.exit(1 if missing else 0)


if __name__ == "__main__":
    main()
