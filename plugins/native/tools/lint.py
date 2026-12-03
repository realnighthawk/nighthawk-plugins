#!/usr/bin/env python3
"""Lint every skill directory: the contract that keeps a skill from disrupting a turn.

A skill is pinned text, bound tools, and a script the model runs. Each of those can hurt a session, so the checks here
are about blast radius as much as syntax: a description with no trigger cannot be selected reliably, a large preload
crowds out discovery, a huge body spends context on every matching turn, a broken include or path removes the skill at
load, and a secret would ship to every tenant. Semantic breadth and collisions are not lintable; the authoring skill's
live selection check covers those. Exits non-zero with every problem listed.
"""

import py_compile
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "skills"
NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
INCLUDE = re.compile(r"\{\{include\s+([^}\s]+)\s*\}\}")
REF = re.compile(r"\{baseDir\}/([A-Za-z0-9_./-]+)")
TOKEN = re.compile(r"^[A-Za-z0-9_.-]+$")

# Exactly the fields skill_hub reads. A typo here is otherwise silent: the skill still loads, with the setting missing.
ALLOWED_FIELDS = {"name", "description", "preload", "tools", "always"}
# The harness-neutral edition carries only what every client understands; the hub fields are the harness adapter's.
GENERIC_FIELDS = {"name", "description"}

# Budgets, measured against the skills as they are: the largest body is ~12.4k, the largest expanded body ~16.7k, the
# standing guide ~2.1k. A skill is pinned into a turn; these are ceilings, not targets.
MAX_DESCRIPTION = 800
MAX_BODY = 20_000
MAX_EXPANDED = 40_000
MAX_ALWAYS_BODY = 6_000
MAX_PRELOAD = 8  # capabilities.MAX_RESOLVED: the most tool schemas a turn can bind

# The description is the retrieval surface (skill_hub matches only it). A description that never says when to use the
# skill cannot be selected reliably; the linter asks for one of the ordinary trigger phrases.
USE_TRIGGER = re.compile(r"(?i)\buse (this|it|when|whenever|for)\b")

SECRET_PATTERNS = [
    re.compile(r"(?i)\b(api[_-]?key|secret|token|password)\s*[:=]\s*['\"][A-Za-z0-9_\-]{16,}['\"]"),
    re.compile(r"\b(sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{30,}|AKIA[0-9A-Z]{16})\b"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
]
# A script runs in the executor: no processes, sockets or environment, and it is called, not started. These were the old CLI shape.
SCRIPT_BANNED = [re.compile(p, re.M) for p in (
    r"^\s*(import|from)\s+(subprocess|socket|argparse|requests|urllib\.request|urllib3|http\.client)\b",
    r"^if __name__ == [\"']__main__[\"']",
    r"\bsys\.(argv|exit)\b", r"\bos\.environ\b",
)]
MODULE_SYNTAX = re.compile(r"^\s*(import\s[^;]*\sfrom\s|import\s*['\"{]|export\s)", re.M)
TEXT_SUFFIXES = {".md", ".py", ".json", ".txt", ".yaml", ".yml", ".sh", ".js", ".ts", ".html", ".css"}


def _csv(value: str) -> list[str]:
    return [part.strip() for part in value.split(",") if part.strip()]


def _preload_entry(entry: str) -> bool:
    server, _, tool = entry.partition("/")
    return bool(server and tool and TOKEN.match(server) and TOKEN.match(tool))


def _tool_entry(entry: str) -> bool:
    parts = entry.split("/")
    return len(parts) in (1, 2) and all(TOKEN.match(part) for part in parts)


def _allowed(entries: list[str]) -> dict[str, set[str] | None]:
    """`tools:` entries -> server -> tool names (None = the whole server), as skill_hub.parse_tools reads it."""
    out: dict[str, set[str] | None] = {}
    for entry in entries:
        server, _, tool = entry.partition("/")
        if not tool:
            out[server] = None
        elif out.get(server, set()) is not None:
            out[server] = out.get(server, set()) | {tool}
    return out


def _frontmatter(md: Path) -> tuple[dict[str, str], str] | None:
    parts = md.read_text(encoding="utf-8").split("---", 2)
    if len(parts) != 3:
        return None
    fields = dict(line.split(":", 1) for line in parts[1].splitlines() if ":" in line and not line.startswith("#"))
    return {k.strip(): v.strip() for k, v in fields.items()}, parts[2]


def lint(skill: Path, md_name: str = "SKILL.md", allowed_fields: set[str] | None = None, full: bool = True) -> list[str]:
    problems: list[str] = []
    allowed = ALLOWED_FIELDS if allowed_fields is None else allowed_fields
    md = skill / md_name
    if not md.is_file():
        return [f"{skill.name}: no {md_name}"]
    parsed = _frontmatter(md)
    if parsed is None:
        return [f"{skill.name}: {md_name} has no frontmatter"]
    fields, body = parsed

    unknown = sorted(set(fields) - allowed)
    if unknown:
        problems.append(f"{skill.name}: unknown frontmatter {unknown}; allowed: {sorted(allowed)}")
    if "engine" in fields:
        problems.append(f"{skill.name}: `engine:` is not a skill field; the shape of a task is chosen when it is started")
    if full and (skill / "phases").exists():
        problems.append(f"{skill.name}: phases/ is not part of a skill; put the procedure in SKILL.md")

    if fields.get("name") != skill.name or not NAME.match(skill.name):
        problems.append(f"{skill.name}: name must equal the directory name (kebab-case), got {fields.get('name')!r}")
    if len(skill.name) > 64:
        problems.append(f"{skill.name}: name is longer than the 64 characters a skill name may have")
    if re.search(r"(?i)\b(anthropic|claude)\b", skill.name):
        problems.append(f"{skill.name}: name may not contain the reserved word 'anthropic' or 'claude'")

    description = fields.get("description", "")
    if not description:
        problems.append(f"{skill.name}: no description")
    elif len(description) > MAX_DESCRIPTION:
        problems.append(f"{skill.name}: description is {len(description)} chars; keep it under {MAX_DESCRIPTION}")
    elif re.search(r"<[^>]+>", description):
        problems.append(f"{skill.name}: description may not contain XML tags")
    always = fields.get("always", "").strip().lower()
    if always not in ("", "true", "false"):
        problems.append(f"{skill.name}: always must be true or false, got {fields.get('always')!r}")
    if always != "true" and description and not USE_TRIGGER.search(description):
        problems.append(f"{skill.name}: description must say when to use it (Use when/for/this ...)")

    if len(body) > MAX_BODY:
        problems.append(f"{skill.name}: {md_name} body is {len(body)} chars; keep it under {MAX_BODY}")
    if always == "true" and len(body) > MAX_ALWAYS_BODY:
        problems.append(
            f"{skill.name}: a standing guide is pinned into every conversation turn; keep it under {MAX_ALWAYS_BODY} chars"
        )

    preload = _csv(fields.get("preload", ""))
    if len(preload) > MAX_PRELOAD:
        problems.append(
            f"{skill.name}: preload binds {len(preload)} tools; at most {MAX_PRELOAD} schemas fit a turn (MAX_RESOLVED)"
        )
    if len(set(preload)) != len(preload):
        problems.append(f"{skill.name}: preload repeats a tool")
    for entry in preload:
        if not _preload_entry(entry):
            problems.append(f"{skill.name}: preload entry {entry!r} must be server/tool")
    tools = _csv(fields.get("tools", ""))
    for entry in tools:
        if not _tool_entry(entry):
            problems.append(f"{skill.name}: tools entry {entry!r} must be server or server/tool")
    # A preloaded tool the skill's own allowlist does not name is unreachable: a task's tool filter reads `tools:`.
    allowed = _allowed([entry for entry in tools if _tool_entry(entry)])
    for entry in preload:
        if not _preload_entry(entry):
            continue
        server, _, tool = entry.partition("/")
        if server not in allowed:
            problems.append(f"{skill.name}: preload {entry!r} is not in tools; the skill's allowlist does not include it")
        elif allowed[server] is not None and tool not in allowed[server]:
            problems.append(f"{skill.name}: preload {entry!r} is not in tools; the skill's allowlist does not include it")

    expanded = len(body)
    for target in INCLUDE.findall(body):
        path = (skill / target).resolve()
        if skill.resolve() not in path.parents or not path.is_file():
            problems.append(f"{skill.name}: include {target!r} is missing or outside the skill")
            continue
        text = path.read_text(encoding="utf-8")
        expanded += len(text)
        # skill_hub expands the body once; a nested include would be shown to the model as literal braces.
        if INCLUDE.search(text):
            problems.append(f"{skill.name}: include {target!r} contains another include; includes are one level only")
    if expanded > MAX_EXPANDED:
        problems.append(f"{skill.name}: expanded body is {expanded} chars; keep it under {MAX_EXPANDED}")

    for ref in REF.findall(body):
        path = (skill / ref).resolve()
        if skill.resolve() not in path.parents or not path.exists():
            problems.append(f"{skill.name}: {{baseDir}}/{ref} is missing or outside the skill")

    if full:
        for script in (skill / "scripts").glob("*.py"):
            try:
                py_compile.compile(str(script), doraise=True)
            except py_compile.PyCompileError as e:
                problems.append(f"{skill.name}: {script.name}: {e.msg}")
            text = script.read_text(encoding="utf-8")
            for banned in SCRIPT_BANNED:
                if banned.search(text):
                    problems.append(f"{skill.name}: {script.name}: {banned.pattern!r}; scripts are modules of functions that reach the world through tenant_worker.skill_sdk")
        # JavaScript and TypeScript scripts are CommonJS modules (exports.f = ...): the engine that runs them has no `import`/`export`.
        for script in [*(skill / "scripts").glob("*.js"), *(skill / "scripts").glob("*.ts")]:
            if script.name.endswith(".d.ts"):
                continue
            if MODULE_SYNTAX.search(script.read_text(encoding="utf-8")):
                problems.append(f"{skill.name}: {script.name}: use `exports.name = ...` and `require(...)`; ES module import/export is not supported")
    if re.search(r"python3?\s+\{baseDir\}/scripts", md.read_text(encoding="utf-8")):
        problems.append(f"{skill.name}: {md_name} runs a script from a shell; call its functions from run_code instead")

    if full:
        for path in skill.rglob("*"):
            if path.is_file() and path.suffix in TEXT_SUFFIXES:
                text = path.read_text(encoding="utf-8", errors="ignore")
                for pattern in SECRET_PATTERNS:
                    if pattern.search(text):
                        problems.append(f"{skill.name}: {path.relative_to(skill)} looks like it contains a secret")
                        break
    return problems


def main() -> int:
    problems: list[str] = []
    for skill in sorted(skill for skill in ROOT.iterdir() if skill.is_dir()):
        problems += lint(skill)
        if (skill / "SKILL.generic.md").is_file():
            problems += lint(skill, "SKILL.generic.md", GENERIC_FIELDS, full=False)
    print("\n".join(problems) or "skills ok")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
