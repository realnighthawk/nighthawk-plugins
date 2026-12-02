"""goal_submit.submit(plan): check a goal plan, try it, and create it all or nothing.

`plan` is the plan itself (a dict with goal, tasks, events) or the path of a JSON file holding it. Returns one dict:
{"ok": False, "problems": [...]} with nothing created, or {"ok": True, ...} describing what was made. On success it also writes
result.json, the receipt the report step reads. Reaches the life engine through the harness (tenant_worker.skill_sdk).
"""

import json
import uuid
from datetime import datetime, timezone

import goalplan
from tenant_worker.skill_sdk import ToolRefused, call_tool


def submit(plan) -> dict:
    if isinstance(plan, str):
        try:
            with open(plan, encoding="utf-8") as f:
                plan = json.load(f)
        except (OSError, ValueError) as e:
            return fail([f"could not read the plan: {e}"])
    if not isinstance(plan, dict):
        return fail(["the plan must be a JSON object with goal, tasks, events"])
    try:
        tz_name = call_tool("life", "settings_get", {})["time_zone"]
        problems = goalplan.check(plan, tz_name, datetime.now(timezone.utc))
        if problems:
            return fail(problems)
        ops, goal_id = goalplan.build_operations(plan, tz_name, lambda: str(uuid.uuid4()))
        call_tool("life", "batch_dry_run", {"operations": ops})
        key = str(uuid.uuid4())
        call_tool("life", "batch_apply", {"idempotency_key": key, "operations": ops})
    except ToolRefused as e:
        return fail([str(e)])
    facts = goalplan.facts(plan, goal_id, key, tz_name)
    with open("result.json", "w", encoding="utf-8") as f:   # the receipt the report step reads
        json.dump(facts, f)
    return facts


def fail(problems: list[str]) -> dict:
    return {"ok": False, "problems": problems}
