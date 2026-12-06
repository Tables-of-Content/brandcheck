"""Load brandcheck YAML rules."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

MATCH_KINDS = {"literal", "word", "regex"}
SEVERITIES = {"error", "warning"}

DEFAULT_EXTENSIONS = (
    "md",
    "markdown",
    "txt",
    "rst",
    "py",
    "yml",
    "yaml",
    "toml",
    "json",
    "html",
    "htm",
    "css",
    "js",
    "ts",
    "jsx",
    "tsx",
    "csv",
    "tsv",
    "ini",
    "cfg",
    "xml",
    "svg",
    "sh",
    "bash",
    "zsh",
    "in",
    "j2",
    "jinja",
    "hbs",
    "njk",
)

DEFAULT_IGNORE = (
    ".git/**",
    ".venv/**",
    "venv/**",
    "__pycache__/**",
    "*.pyc",
    "*.egg-info/**",
    ".mypy_cache/**",
    ".pytest_cache/**",
)


@dataclass(frozen=True)
class Rule:
    id: str
    pattern: str
    match: str = "literal"
    ignore_case: bool = True
    severity: str = "error"
    note: str = ""


@dataclass(frozen=True)
class Config:
    rules: tuple[Rule, ...]
    ignore: tuple[str, ...]
    extensions: tuple[str, ...]
    source: Path


def load_config(path: Path) -> Config:
    path = path.resolve()
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(raw, dict):
        raise ValueError(f"Config {path} must be a YAML mapping.")

    rules_raw = raw.get("rules") or []
    if not isinstance(rules_raw, list):
        raise ValueError("Config 'rules' must be a list.")

    rules: list[Rule] = []
    for i, item in enumerate(rules_raw):
        if not isinstance(item, dict):
            raise ValueError(f"Rule {i} must be a mapping.")
        rule_id = str(item.get("id") or "").strip()
        pattern = item.get("pattern")
        if not rule_id:
            raise ValueError(f"Rule {i} is missing 'id'.")
        if not isinstance(pattern, str) or pattern == "":
            raise ValueError(f"Rule {rule_id!r} is missing 'pattern'.")
        kind = str(item.get("match") or "literal").lower()
        if kind not in MATCH_KINDS:
            raise ValueError(
                f"Rule {rule_id!r} has unknown match {kind!r}. "
                f"Use one of: {', '.join(sorted(MATCH_KINDS))}."
            )
        severity = str(item.get("severity") or "error").lower()
        if severity not in SEVERITIES:
            raise ValueError(
                f"Rule {rule_id!r} has unknown severity {severity!r}. "
                f"Use one of: {', '.join(sorted(SEVERITIES))}."
            )
        ignore_case = bool(item.get("ignore_case", True))
        note = str(item.get("note") or "")
        rules.append(
            Rule(
                id=rule_id,
                pattern=pattern,
                match=kind,
                ignore_case=ignore_case,
                severity=severity,
                note=note,
            )
        )

    ignore = list(DEFAULT_IGNORE)
    extra_ignore = raw.get("ignore") or []
    if not isinstance(extra_ignore, list):
        raise ValueError("Config 'ignore' must be a list.")
    for pat in extra_ignore:
        if isinstance(pat, str) and pat not in ignore:
            ignore.append(pat)

    extensions_raw = raw.get("extensions")
    if extensions_raw is None:
        extensions = tuple(DEFAULT_EXTENSIONS)
    else:
        if not isinstance(extensions_raw, list) or not all(
            isinstance(x, str) and x for x in extensions_raw
        ):
            raise ValueError("Config 'extensions' must be a list of extensions.")
        extensions = tuple(ext.lstrip(".").lower() for ext in extensions_raw)

    return Config(
        rules=tuple(rules),
        ignore=tuple(ignore),
        extensions=extensions,
        source=path,
    )
