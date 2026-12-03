"""The signed-in-browser skill against the workstation browser's tool contract (tests/contracts/browser-tools.json).

The workstation serves chrome-devtools-mcp behind supergateway (the hub connection `browser`, the router's /mcp/browser).
The skill tells the model to call `browser__*` tools by name and to preload some of them. A tool the workstation does not
serve is a step that cannot run, and a preload outside the skill's own allowlist is bound but unreachable. The order of
the steps is the skill's point (a sign-in is the person's, on the live desktop), so that is held here too.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT.parent / "mission-control" / "skills" / "signed-in-browser"
CONTRACT = json.loads((ROOT / "tests" / "contracts" / "browser-tools.json").read_text())
TOOLS = set(CONTRACT["tools"])
TOOL = re.compile(r"\bbrowser__([a-z_]+)\b")


def parts():
    text = (SKILL / "SKILL.md").read_text()
    front, body = text.split("---\n", 2)[1:]
    fields = dict(line.split(": ", 1) for line in front.strip().splitlines())
    return fields, body


def section(body, number):
    return re.search(rf"^## {number}\. .*?(?=^## |\Z)", body, re.S | re.M).group(0)


def test_every_tool_the_skill_names_is_one_the_browser_serves():
    texts = [(SKILL / "SKILL.md").read_text()] + [p.read_text() for p in (SKILL / "references").glob("*.md")]
    named = {m.group(1) for text in texts for m in TOOL.finditer(text)}
    assert named, "the skill names no browser tool"
    assert named <= TOOLS, sorted(named - TOOLS)


def test_the_preload_is_the_browsers_tools_and_inside_the_skills_allowlist():
    fields, _ = parts()
    preload = [e.strip() for e in fields["preload"].split(",")]
    assert fields["tools"].strip() == CONTRACT["server"]
    assert all(e.startswith(CONTRACT["server"] + "/") for e in preload)
    assert {e.split("/", 1)[1] for e in preload} <= TOOLS
    assert len(preload) <= 8


def test_the_skill_opens_its_own_page_and_leaves_other_pages_alone():
    _, body = parts()
    find = section(body, 1)
    assert "browser__list_pages" in find and "browser__new_page" in find
    assert "Never navigate, click, fill or close a" in body
    assert "open your own tab" in body


def test_a_sign_in_is_the_persons_on_the_live_desktop():
    _, body = parts()
    step = section(body, 3)
    assert "Workstation screen" in step
    assert "Do not type, click or read the sign-in form yourself" in step
    assert "browser__take_snapshot" in step


def test_there_is_no_session_or_profile_lifecycle_left():
    _, body = parts()
    text = (SKILL / "SKILL.md").read_text()
    for gone in ("save_auth_profile", "create_session", "close_session", "list_sessions",
                 "request_human_takeover", "list_auth_profiles", "execute_action"):
        assert gone not in text, gone
    assert "nothing to save" in body


def test_the_inputs_the_skill_relies_on_exist():
    inputs = CONTRACT["inputs"]
    assert {"pageId"} <= set(inputs["take_snapshot"])
    assert {"pageId", "uid"} <= set(inputs["click"])
    assert {"pageId", "uid", "value"} <= set(inputs["fill"])
    assert "url" in inputs["new_page"]
    _, body = parts()
    for field in ("pageId", "uid"):
        assert field in body, field


def test_the_skill_names_itself_as_the_fallback_for_a_missing_or_weaker_tool():
    _, body = parts()
    fallback = re.search(r"^## When another skill needs a web fallback.*?(?=^## |\Z)", body, re.S | re.M).group(0)
    assert "Follow this skill" in fallback
    assert "not a way around an approval" in fallback
    assert "JavaScript-only UI" in fallback


def test_the_skill_never_asks_the_model_to_handle_a_credential():
    _, body = parts()
    assert "Never ask for, read or type a password" in body
    assert "Do not use `browser__evaluate_script` or any tool to read cookies, tokens or storage" in body
