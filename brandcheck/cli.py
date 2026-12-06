"""Command-line interface for brandcheck."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from brandcheck import __version__
from brandcheck.config import load_config
from brandcheck.scan import Hit, scan_paths


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="brandcheck",
        description="Scan text files for banned or discouraged terms.",
    )
    parser.add_argument(
        "paths",
        nargs="+",
        type=Path,
        help="Files or directories to scan.",
    )
    parser.add_argument(
        "--config",
        "-c",
        type=Path,
        required=True,
        help="YAML rules file.",
    )
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Output format. Default: text.",
    )
    parser.add_argument(
        "--fail-on-warning",
        action="store_true",
        help="Exit with status 1 when warnings are present, even if there are no errors.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def _format_text(hits: list[Hit]) -> str:
    lines: list[str] = []
    for hit in hits:
        note = f" ({hit.note})" if hit.note else ""
        lines.append(
            f"{hit.path}:{hit.line}:{hit.column}: {hit.severity}: "
            f"{hit.rule_id}: {hit.excerpt}{note}"
        )
    errors = sum(1 for h in hits if h.severity == "error")
    warnings = sum(1 for h in hits if h.severity == "warning")
    if hits:
        lines.append(f"{len(hits)} hit(s): {errors} error(s), {warnings} warning(s).")
    else:
        lines.append("No hits.")
    return "\n".join(lines)


def _format_json(hits: list[Hit]) -> str:
    payload = [
        {
            "path": str(hit.path),
            "line": hit.line,
            "column": hit.column,
            "rule_id": hit.rule_id,
            "severity": hit.severity,
            "pattern": hit.pattern,
            "excerpt": hit.excerpt,
            "note": hit.note,
        }
        for hit in hits
    ]
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        config = load_config(args.config)
        hits = scan_paths(list(args.paths), config)
    except (OSError, ValueError) as exc:
        print(f"brandcheck: {exc}", file=sys.stderr)
        return 2

    if args.format == "json":
        print(_format_json(hits))
    else:
        print(_format_text(hits))

    errors = any(h.severity == "error" for h in hits)
    warnings = any(h.severity == "warning" for h in hits)
    if errors or (args.fail_on_warning and warnings):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
