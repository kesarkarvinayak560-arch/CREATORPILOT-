"""Prompt templates with versions, loaded from markdown files with front matter.

A template file looks like::

    ---
    name: title_variants
    version: 2
    system: You write YouTube titles ...
    ---
    Topic: $topic
    ...

Variables use ``$name`` (``string.Template``), so braces in JSON examples need
no escaping. Missing variables raise instead of silently rendering blanks.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from string import Template

DEFAULT_DIR = Path(__file__).resolve().parents[1] / "recommendation-engine" / "prompts"
_FRONT = re.compile(r"^---\s*\n(.*?)\n---\s*\n(.*)$", re.S)


@dataclass(frozen=True)
class PromptTemplate:
    name: str
    version: int
    system: str
    body: str
    variables: frozenset[str] = field(default_factory=frozenset)

    def render(self, values: dict[str, object]) -> str:
        missing = self.variables - values.keys()
        if missing:
            raise KeyError(f"prompt {self.name} is missing variables: {sorted(missing)}")
        return Template(self.body).substitute({k: _fmt(v) for k, v in values.items()})

    @property
    def key(self) -> str:
        return f"{self.name}@v{self.version}"


def _fmt(value: object) -> str:
    if isinstance(value, list | tuple):
        return "\n".join(f"- {v}" for v in value) or "(none)"
    return "" if value is None else str(value)


def parse_template(text: str) -> PromptTemplate:
    match = _FRONT.match(text.lstrip("﻿"))
    if not match:
        raise ValueError("prompt file needs a --- front matter block")
    meta: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            key, _, value = line.partition(":")
            meta[key.strip()] = value.strip()
    body = match.group(2).strip()
    names = {m.group("named") or m.group("braced") for m in Template.pattern.finditer(body)}
    return PromptTemplate(
        name=meta["name"],
        version=int(meta.get("version", "1")),
        system=meta.get("system", ""),
        body=body,
        variables=frozenset(n for n in names if n),
    )


class PromptManager:
    def __init__(self, directory: Path | None = None) -> None:
        self._dir = directory or DEFAULT_DIR
        self._cache: dict[str, PromptTemplate] = {}

    def get(self, name: str) -> PromptTemplate:
        if name not in self._cache:
            path = self._dir / f"{name}.md"
            if not path.is_file():
                raise FileNotFoundError(f"no prompt template {name!r} in {self._dir}")
            self._cache[name] = parse_template(path.read_text(encoding="utf-8"))
        return self._cache[name]

    def names(self) -> list[str]:
        return sorted(p.stem for p in self._dir.glob("*.md") if p.stem.lower() != "readme")
