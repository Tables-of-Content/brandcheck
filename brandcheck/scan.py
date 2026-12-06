"""Walk paths and collect rule hits."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from brandcheck.config import Config, Rule
from brandcheck.globs import path_ignored


@dataclass(frozen=True)
class Hit:
    path: Path
    line: int
    column: int
    rule_id: str
    severity: str
    pattern: str
    excerpt: str
    note: str


def _compile_rule(rule: Rule) -> re.Pattern[str]:
    flags = re.IGNORECASE if rule.ignore_case else 0
    if rule.match == "regex":
        try:
            return re.compile(rule.pattern, flags)
        except re.error as exc:
            raise ValueError(f"Rule {rule.id!r} has an invalid regular expression: {exc}") from exc
    escaped = re.escape(rule.pattern)
    if rule.match == "word":
        return re.compile(r"(?<![A-Za-z0-9_])" + escaped + r"(?![A-Za-z0-9_])", flags)
    return re.compile(escaped, flags)


def compile_rules(rules: tuple[Rule, ...]) -> list[tuple[Rule, re.Pattern[str]]]:
    return [(rule, _compile_rule(rule)) for rule in rules]


def _is_binary(path: Path) -> bool:
    try:
        chunk = path.read_bytes()[:8192]
    except OSError:
        return True
    return b"\0" in chunk


def _iter_files(root: Path, config: Config, scan_root: Path) -> list[Path]:
    files: list[Path] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if path.is_symlink():
            continue
        try:
            rel = path.resolve().relative_to(scan_root.resolve()).as_posix()
        except ValueError:
            continue
        if path_ignored(rel, config.ignore):
            continue
        suffix = path.suffix.lstrip(".").lower()
        if suffix not in config.extensions:
            continue
        files.append(path)
    return files


def _collect_from_text(
    path: Path, text: str, compiled: list[tuple[Rule, re.Pattern[str]]]
) -> list[Hit]:
    hits: list[Hit] = []
    for line_no, line in enumerate(text.splitlines(), start=1):
        for rule, rx in compiled:
            for match in rx.finditer(line):
                excerpt = line.strip()
                if len(excerpt) > 160:
                    excerpt = excerpt[:157] + "..."
                hits.append(
                    Hit(
                        path=path,
                        line=line_no,
                        column=match.start() + 1,
                        rule_id=rule.id,
                        severity=rule.severity,
                        pattern=rule.pattern,
                        excerpt=excerpt,
                        note=rule.note,
                    )
                )
    return hits


def scan_file(
    path: Path, compiled: list[tuple[Rule, re.Pattern[str]]]
) -> list[Hit]:
    if _is_binary(path):
        return []
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    return _collect_from_text(path, text, compiled)


def scan_paths(paths: list[Path], config: Config) -> list[Hit]:
    compiled = compile_rules(config.rules)
    hits: list[Hit] = []
    for raw in paths:
        path = raw.resolve()
        if path.is_file():
            scan_root = path.parent
            try:
                rel = path.relative_to(scan_root).as_posix()
            except ValueError:
                rel = path.name
            if path_ignored(rel, config.ignore) or path_ignored(path.name, config.ignore):
                continue
            suffix = path.suffix.lstrip(".").lower()
            if suffix not in config.extensions:
                continue
            hits.extend(scan_file(path, compiled))
        elif path.is_dir():
            for file_path in _iter_files(path, config, scan_root=path):
                hits.extend(scan_file(file_path, compiled))
        else:
            raise FileNotFoundError(f"No such file or directory: {raw}")
    hits.sort(key=lambda h: (str(h.path), h.line, h.column, h.rule_id))
    return hits
