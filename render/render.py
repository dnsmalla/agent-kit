#!/usr/bin/env python3
"""Render MASTER.md from system.yaml + templates.

Usage: render.py <system.yaml> [--ai-dir DIR] [--out PATH]

The renderer is stdlib-only (plus PyYAML, which is already a dependency
of the env_setting tooling).

Available template placeholders (closed set; ``${unknown}`` raises):

- ``${project_name}``         — project.name
- ``${project_description}``  — advisor.description
- ``${security_level}``       — advisor.securityLevel
- ``${platforms_list}``       — comma-joined active platform names
- ``${active_stacks_list}``   — comma-joined unique active languages
- ``${platform_paths_table}`` — markdown table of platform/path/language
- ``${test_stages_summary}``  — comma-joined testing.stages[].name
- ``${theme_summary}``        — "primary <hex>, font <name>"
- ``${render_timestamp}``     — UTC ISO-8601 (override with SC_RENDER_TIMESTAMP)
- ``${template_version}``     — contents of templates/VERSION
- ``${stacks}``               — concatenated active stack-rule files
- ``${project_memory}``       — formatted memory section (or empty)

Special directive: ``${include:<rel-path>}`` inlines a file from inside
``ai_dir`` (sandboxed; absolute paths and traversal are rejected).
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from string import Template

import yaml

INCLUDE_RE = re.compile(r"\$\{include:([^}]+)\}")

REQUIRED_FIELDS = [
    ("project", "name"),
    ("advisor", "description"),
    ("advisor", "securityLevel"),
]

# Schema versions of system.yaml that this renderer accepts.
# Bump the schema (and add to this tuple) only when the system.yaml *shape*
# changes in a breaking way — not for additive fields. Migrations between
# schema versions live alongside the bump.
SUPPORTED_SCHEMA_VERSIONS = (1,)
DEFAULT_SCHEMA_VERSION = 1


def check_schema_version(data: dict) -> tuple[int | None, str | None]:
    """Validate system.yaml's schema_version. Return (version, error_message_or_None).

    - If `schema_version` is missing: returns (DEFAULT_SCHEMA_VERSION, warning).
      Caller prints warning to stderr and continues — keeps existing projects
      working when they pull a renderer that newly added this contract.
    - If present and supported: returns (n, None).
    - If present and unsupported: returns (n, error). Caller prints error and exits 1.
    """
    if "schema_version" not in data:
        return (
            DEFAULT_SCHEMA_VERSION,
            f"warning: schema_version not declared in system.yaml; "
            f"assuming v{DEFAULT_SCHEMA_VERSION}. Add 'schema_version: {DEFAULT_SCHEMA_VERSION}' "
            f"at the top of system.yaml to silence this warning and pin the contract.",
        )
    declared = data["schema_version"]
    if not isinstance(declared, int):
        return (
            None,
            f"error: schema_version must be an integer, got {type(declared).__name__}",
        )
    if declared not in SUPPORTED_SCHEMA_VERSIONS:
        return (
            declared,
            f"error: system.yaml declares schema_version: {declared}, but this "
            f"renderer only supports {list(SUPPORTED_SCHEMA_VERSIONS)}. "
            f"Update the system-controller / env_setting submodules, or migrate "
            f"system.yaml to a supported version.",
        )
    return (declared, None)


def validate(data: dict) -> list[str]:
    """Return a list of dotted-paths to missing required fields."""
    missing: list[str] = []
    for path in REQUIRED_FIELDS:
        cur: object = data
        for key in path:
            if not isinstance(cur, dict) or key not in cur:
                missing.append(".".join(path))
                break
            cur = cur[key]
    return missing


def _resolve_timestamp() -> str:
    """Return frozen timestamp from SC_RENDER_TIMESTAMP env, else current UTC."""
    override = os.environ.get("SC_RENDER_TIMESTAMP")
    if override:
        return override
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _platforms_list(data: dict) -> str:
    return ", ".join(p["name"] for p in data.get("platforms", []) if p.get("active", False))


def _active_stacks_list(data: dict) -> str:
    seen: list[str] = []
    for p in data.get("platforms", []):
        if not p.get("active", False):
            continue
        lang = p.get("language")
        if lang and lang not in seen:
            seen.append(lang)
    return ", ".join(seen)


def _platform_paths_table(data: dict) -> str:
    rows = ["| Platform | Path | Language |", "|---|---|---|"]
    for p in data.get("platforms", []):
        if not p.get("active", False):
            continue
        rows.append(f"| {p['name']} | `{p['path']}` | {p.get('language', '?')} |")
    return "\n".join(rows)


def _test_stages_summary(data: dict) -> str:
    stages = (data.get("testing") or {}).get("stages") or []
    return ", ".join(s.get("name", "?") for s in stages) or "(none)"


def _theme_summary(data: dict) -> str:
    theme = data.get("theme") or {}
    primary = (theme.get("colors") or {}).get("primary", "n/a")
    font = (theme.get("typography") or {}).get("fontFamily", "n/a")
    return f"primary {primary}, font {font}"


def _template_version(ai_dir: Path) -> str:
    vfile = ai_dir / "templates" / "VERSION"
    return vfile.read_text(encoding="utf-8").strip() if vfile.is_file() else "0.0.0"


# Curated memory files inlined into MASTER.md. Order is intentional:
# facts (what is), decisions (what was chosen and why), preferences (settings).
# activity.md / graph.json / usage.json are deliberately excluded — rolling-log /
# machine-state, not LLM-relevant context.
MEMORY_FILES = ("facts", "decisions", "preferences")


def _strip_control_chars(text: str) -> str:
    """Remove ASCII/C0 control characters except common whitespace (tab, newline, CR)."""
    return "".join(c for c in text if c in "\t\n\r" or ord(c) >= 0x20)


def _read_memory_file(path: Path) -> str:
    """Read a memory file, surfacing encoding issues instead of swallowing them.

    Previously the renderer used ``errors="replace"``, which silently turns
    malformed bytes into ``U+FFFD`` (the replacement character). That made
    encoding bugs invisible: a corrupted memory file would render with
    garbled text rather than failing the build.

    New behaviour:

    * Strict UTF-8 decode first. On success — return the content.
    * On ``UnicodeDecodeError``, emit a single ``warning:`` line to stderr
      with the file path so the user knows *something* is off, then fall
      back to a replacement decode so the render still succeeds (memory is
      best-effort context, not a hard requirement).

    The fallback ensures the renderer remains forward-compatible — a single
    bad byte in one memory file shouldn't break the whole MASTER.md build —
    but the warning gives the user a fighting chance to spot the problem.
    """
    try:
        return path.read_text(encoding="utf-8").rstrip()
    except UnicodeDecodeError as exc:
        print(
            f"warning: memory file {path} contains invalid UTF-8 "
            f"(byte {exc.start}: {exc.reason}); rendering with replacement chars",
            file=sys.stderr,
        )
        return path.read_text(encoding="utf-8", errors="replace").rstrip()


def _project_memory(system_yaml: Path) -> str:
    memory_dir = system_yaml.parent / "memory"
    if not memory_dir.is_dir():
        return ""
    chunks: list[str] = []
    for name in MEMORY_FILES:
        path = memory_dir / f"{name}.md"
        if path.is_file():
            content = _read_memory_file(path)
            chunks.append(_strip_control_chars(content))
    if not chunks:
        return ""
    return "## Project memory\n\n" + "\n\n---\n\n".join(chunks)


class TemplateIncludeError(ValueError):
    """Raised when an include directive cannot be resolved safely.

    Includes are sandboxed to ai_dir to prevent rendered MASTER.md (which is
    auto-loaded by every LLM tool) from inlining arbitrary host files.
    """


def expand_includes(template_text: str, ai_dir: Path) -> str:
    """Replace ${include:path} directives with the file contents.

    Security contract:
    - Path must be relative to ai_dir; absolute paths are rejected.
    - The resolved path must remain inside ai_dir; '..' traversal that escapes
      ai_dir is rejected.
    - Missing files raise TemplateIncludeError (no silent fallback to empty
      string — that would let typos quietly delete required sections).
    """
    ai_dir_resolved = ai_dir.resolve()

    def _sub(match: "re.Match[str]") -> str:
        rel = match.group(1).strip()
        rel_path = Path(rel)
        if rel_path.is_absolute():
            raise TemplateIncludeError(
                f"include must be a path relative to ai_dir; got absolute path: {rel}"
            )
        path = (ai_dir / rel_path).resolve()
        try:
            path.relative_to(ai_dir_resolved)
        except ValueError:
            raise TemplateIncludeError(
                f"include {rel!r} resolves to {path}, which is outside ai_dir "
                f"({ai_dir_resolved}); path traversal not allowed"
            )
        if not path.is_file():
            raise TemplateIncludeError(
                f"include not found: {rel} (looked at {path})"
            )
        return path.read_text(encoding="utf-8")

    return INCLUDE_RE.sub(_sub, template_text)


def render(system_yaml: Path, ai_dir: Path, out_path: Path) -> int:
    if not system_yaml.is_file():
        print(f"error: system.yaml not found at {system_yaml}", file=sys.stderr)
        return 1
    try:
        data = yaml.safe_load(system_yaml.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        print(f"error: malformed YAML in {system_yaml}: {exc}", file=sys.stderr)
        return 1
    if not isinstance(data, dict):
        print(f"error: {system_yaml} did not parse to a mapping (got {type(data).__name__})", file=sys.stderr)
        return 1
    schema_version, schema_msg = check_schema_version(data)
    if schema_msg is not None:
        print(schema_msg, file=sys.stderr)
        if schema_version is None or schema_version not in SUPPORTED_SCHEMA_VERSIONS:
            return 1
    missing = validate(data)
    if missing:
        print(f"error: missing required fields in {system_yaml}: {', '.join(missing)}", file=sys.stderr)
        return 1
    active_platforms = [p for p in data.get("platforms", []) if p.get("active", False)]
    if not active_platforms:
        print(
            f"error: {system_yaml} has no active platforms. "
            f"Declare at least one entry under 'platforms:' with 'active: true' "
            f"(or set 'active: true' on an existing entry).",
            file=sys.stderr,
        )
        return 1
    template_text = (ai_dir / "templates" / "MASTER.md.tmpl").read_text(encoding="utf-8")
    try:
        expanded = expand_includes(template_text, ai_dir)
    except TemplateIncludeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    # Collect unique active languages preserving declaration order
    languages: list[str] = []
    for plat in data.get("platforms", []):
        if not plat.get("active", False):
            continue
        lang = plat.get("language")
        if lang and lang not in languages:
            languages.append(lang)

    stack_chunks: list[str] = []
    for lang in languages:
        stack_path = ai_dir / "stacks" / f"{lang}.md"
        if stack_path.is_file():
            stack_chunks.append(stack_path.read_text(encoding="utf-8"))
        else:
            print(f"warn: no stack file for language '{lang}' (expected {stack_path})", file=sys.stderr)

    values = {
        "project_name": data["project"]["name"],
        "project_description": data["advisor"]["description"],
        "security_level": data["advisor"]["securityLevel"],
        "platforms_list": _platforms_list(data),
        "active_stacks_list": _active_stacks_list(data),
        "platform_paths_table": _platform_paths_table(data),
        "test_stages_summary": _test_stages_summary(data),
        "theme_summary": _theme_summary(data),
        "render_timestamp": _resolve_timestamp(),
        "template_version": _template_version(ai_dir),
        "stacks": "\n\n".join(stack_chunks),
        "project_memory": _project_memory(system_yaml),
    }
    try:
        rendered = Template(expanded).substitute(values)
    except KeyError as exc:
        print(f"error: template references undefined placeholder: {exc}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"error: malformed placeholder in template: {exc}", file=sys.stderr)
        return 1
    out_path.write_text(rendered, encoding="utf-8")
    if languages and not stack_chunks:
        # Active platforms exist but no stack file matched — every per-language
        # warn was emitted above, but a final summary helps the user notice.
        print(
            f"warn: rendered with NO stack content. {len(languages)} active language(s) "
            f"({', '.join(languages)}) but no matching ai/stacks/<lang>.md file. "
            f"MASTER.md will lack per-stack rules.",
            file=sys.stderr,
        )
    print(f"rendered {out_path} ({len(rendered)} bytes, {len(stack_chunks)} stacks)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render MASTER.md from system.yaml.")
    parser.add_argument("system_yaml", type=Path)
    parser.add_argument("--ai-dir", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)
    out = args.out or (args.ai_dir / "MASTER.md")
    return render(args.system_yaml, args.ai_dir, out)


if __name__ == "__main__":
    sys.exit(main())
