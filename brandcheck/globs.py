"""Gitignore-style glob matching for relative paths."""

from __future__ import annotations

import re
from collections.abc import Sequence


def _glob_to_regex(pattern: str) -> re.Pattern[str]:
    p = pattern.replace("\\", "/").lstrip("./")
    buf: list[str] = []
    i = 0
    while i < len(p):
        if p.startswith("/**", i):
            buf.append("(?:/.*)?")
            i += 3
        elif p.startswith("**", i):
            buf.append(".*")
            i += 2
        elif p[i] == "*":
            buf.append("[^/]*")
            i += 1
        elif p[i] == "?":
            buf.append("[^/]")
            i += 1
        else:
            buf.append(re.escape(p[i]))
            i += 1
    body = "".join(buf)
    if "/" not in p.rstrip("/"):
        body = r"(?:.*/)?" + body
    return re.compile(r"^" + body + r"$")


def path_ignored(rel: str, patterns: Sequence[str]) -> bool:
    rel = rel.replace("\\", "/").lstrip("./")
    if not rel:
        return False
    candidates = {rel}
    parts = rel.split("/")
    for i in range(len(parts)):
        candidates.add("/".join(parts[i:]))
    compiled = [_glob_to_regex(p) for p in patterns if p and not p.strip().startswith("#")]
    return any(rx.match(c) for rx in compiled for c in candidates)
