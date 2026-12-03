"""A skill is a procedure with a bounded blast radius: no engine, no phases, a selectable description, a small preload,
resolvable paths, compiling scripts, no secrets."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_lint_accepts_the_skills_as_they_are():
    out = subprocess.run([sys.executable, str(ROOT / "tools" / "lint.py")], capture_output=True, text=True)
    assert out.returncode == 0, out.stdout


@pytest.fixture
def broken(tmp_path, monkeypatch):
    sys.path.insert(0, str(ROOT / "tools"))
    import lint
    monkeypatch.setattr(lint, "ROOT", tmp_path)
    yield lint, tmp_path
    sys.path.remove(str(ROOT / "tools"))


def _skill(root, name, front, files):
    d = root / name
    d.mkdir()
    (d / "SKILL.md").write_text(f"---\nname: {name}\ndescription: Use when testing this skill.\n{front}---\nbody\n")
    for rel, text in files.items():
        (d / rel).parent.mkdir(parents=True, exist_ok=True)
        (d / rel).write_text(text)
    return d


def _rewrite(d, front="", body="body\n"):
    (d / "SKILL.md").write_text(f"---\nname: demo\ndescription: Use when testing this skill.\n{front}---\n{body}")


def test_a_well_formed_skill_passes(broken):
    lint, root = broken
    d = _skill(root, "demo", "preload: life/goals_list\ntools: life, finance/series_get\n", {"scripts/x.py": "print(1)\n"})
    assert lint.lint(d) == []


@pytest.mark.parametrize("front,files,expect", [
    ("engine: plan\n", {}, "not a skill field"),
    ("", {"phases/gather.md": "x"}, "phases/ is not part of a skill"),
])
def test_lint_rejects_a_skill_that_names_an_engine_or_ships_phases(broken, front, files, expect):
    lint, root = broken
    d = _skill(root, "demo", front, files)
    assert any(expect in p for p in lint.lint(d))


def test_lint_rejects_an_include_that_is_missing(broken):
    lint, root = broken
    d = _skill(root, "demo", "", {"prompts/x.md": "x"})
    (d / "SKILL.md").write_text("---\nname: demo\ndescription: Use when testing.\n---\n{{include prompts/none.md}}\n")
    assert any("include" in p for p in lint.lint(d))


def test_lint_rejects_an_unknown_frontmatter_field(broken):
    lint, root = broken
    d = _skill(root, "demo", "tool: life\n", {})
    assert any("unknown frontmatter" in p for p in lint.lint(d))


@pytest.mark.parametrize("name,expect", [("a" * 65, "longer than the 64"), ("claude-helper", "reserved word")])
def test_lint_rejects_a_name_the_platform_refuses(broken, name, expect):
    lint, root = broken
    assert any(expect in p for p in lint.lint(_skill(root, name, "", {})))


def test_lint_rejects_an_xml_tag_in_a_description(broken):
    lint, root = broken
    d = _skill(root, "demo", "", {})
    (d / "SKILL.md").write_text("---\nname: demo\ndescription: Use when <b>testing</b> this skill.\n---\nbody\n")
    assert any("XML tags" in p for p in lint.lint(d))


def test_lint_accepts_a_generic_edition_with_only_the_common_fields(broken):
    lint, root = broken
    d = _skill(root, "demo", "", {})
    (d / "SKILL.generic.md").write_text("---\nname: demo\ndescription: Use when testing this skill.\n---\nbody\n")
    assert lint.lint(d, "SKILL.generic.md", lint.GENERIC_FIELDS, full=False) == []


def test_lint_rejects_a_harness_field_in_the_generic_edition(broken):
    lint, root = broken
    d = _skill(root, "demo", "", {})
    (d / "SKILL.generic.md").write_text(
        "---\nname: demo\ndescription: Use when testing.\npreload: life/goals_list\n---\nbody\n"
    )
    assert any("unknown frontmatter" in p for p in lint.lint(d, "SKILL.generic.md", lint.GENERIC_FIELDS, full=False))


def test_lint_rejects_a_description_that_never_says_when(broken):
    lint, root = broken
    d = _skill(root, "demo", "", {})
    (d / "SKILL.md").write_text("---\nname: demo\ndescription: Handles goals.\n---\nbody\n")
    assert any("must say when to use it" in p for p in lint.lint(d))


def test_lint_accepts_an_always_skill_without_a_trigger_phrase(broken):
    lint, root = broken
    d = _skill(root, "demo", "always: true\n", {})
    (d / "SKILL.md").write_text("---\nname: demo\ndescription: Standing guide to the thing.\nalways: true\n---\nbody\n")
    assert lint.lint(d) == []


def test_lint_rejects_a_standing_guide_that_is_too_long(broken):
    lint, root = broken
    d = _skill(root, "demo", "always: true\n", {})
    _rewrite(d, "always: true\n", "x" * 6001)
    assert any("standing guide" in p for p in lint.lint(d))


def test_lint_rejects_a_preload_without_a_server_tool_pair(broken):
    lint, root = broken
    d = _skill(root, "demo", "preload: life\n", {})
    assert any("must be server/tool" in p for p in lint.lint(d))


def test_lint_rejects_a_preload_the_skills_own_allowlist_does_not_include(broken):
    lint, root = broken
    d = _skill(root, "demo", "preload: life/goals_list\ntools: finance\n", {})
    assert any("not in tools" in p for p in lint.lint(d))


def test_lint_rejects_more_preloads_than_a_turn_can_bind(broken):
    lint, root = broken
    front = "preload: " + ", ".join(f"life/t{i}" for i in range(9)) + "\n"
    d = _skill(root, "demo", front, {})
    assert any("MAX_RESOLVED" in p for p in lint.lint(d))


def test_lint_rejects_a_missing_base_dir_reference(broken):
    lint, root = broken
    d = _skill(root, "demo", "", {})
    _rewrite(d, "", "Run {baseDir}/scripts/none.py\n")
    assert any("{baseDir}/scripts/none.py" in p for p in lint.lint(d))


def test_lint_rejects_a_nested_include(broken):
    lint, root = broken
    d = _skill(root, "demo", "", {"prompts/a.md": "{{include prompts/b.md}}", "prompts/b.md": "x"})
    _rewrite(d, "", "{{include prompts/a.md}}\n")
    assert any("one level only" in p for p in lint.lint(d))


def test_the_routing_corpus_covers_every_routable_skill():
    """Selection is semantic, but its labelled cases are an artifact: keep them shaped and complete."""
    data = json.loads((ROOT / "tests" / "contracts" / "routing-cases.json").read_text())
    cases = data["cases"]
    assert all(set(c) == {"request", "expect"} and c["request"].strip() for c in cases)
    routable = set()
    for path in (ROOT / "skills").glob("*/SKILL.md"):
        front = path.read_text().split("---", 2)[1]
        if not any(line.strip() == "always: true" for line in front.splitlines()):
            routable.add(path.parent.name)
    expected = {c["expect"] for c in cases if c["expect"]}
    assert expected <= routable, f"routing cases name unknown skills: {sorted(expected - routable)}"
    assert routable <= expected, f"skills with no routing case: {sorted(routable - expected)}"
    assert any(c["expect"] is None for c in cases), "keep null cases so false positives are measured"
    requests = [c["request"] for c in cases]
    assert len(requests) == len(set(requests)), "duplicate routing request"


def test_view_builder_stays_loadable_in_a_conversation():
    """load_skills refuses a skill over 4,000 chars in a conversation; view-builder is loaded that way after a result."""
    body = (ROOT / "skills" / "view-builder" / "SKILL.md").read_text().split("---", 2)[2]
    assert len(body) <= 4000


def test_lint_rejects_a_secret(broken):
    lint, root = broken
    d = _skill(root, "demo", "", {"references/notes.md": "token = 'sk-" + "a" * 30 + "'\n"})
    assert any("contains a secret" in p for p in lint.lint(d))


def test_a_javascript_or_typescript_script_must_be_commonjs(broken):
    lint, root = broken
    good = _skill(root, "good", "", {"scripts/a.ts": "const sdk = require('skill_sdk');\nexports.f = (x: number) => x;\n", "scripts/b.js": "exports.g = 1;\n"})
    assert lint.lint(good) == []
    bad = _skill(root, "bad", "", {"scripts/a.ts": "import { x } from './y';\nexport function f() {}\n"})
    assert any("not supported" in p for p in lint.lint(bad))
    assert any("not supported" in p for p in lint.lint(_skill(root, "bad2", "", {"scripts/c.js": "export const z = 1;\n"})))
