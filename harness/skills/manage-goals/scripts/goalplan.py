"""The mechanical part of setting up a goal: check a plan, turn it into the engine's batch, describe what was made.

Pure functions, no network: goal_submit supplies the time zone, the clock and the ids, and does the calls. Rules mirror the
life engine's own (task/goal validation) so every problem in a plan is found in one pass, before the engine would stop at
the first. A plan is a goal and its tasks. Events, reminders and repeats are the person's calendar, not the engine's: the
manage-calendar skill creates them in whatever calendar is connected.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

# A batch holds at most 50 operations and every task needs its own link to the goal, so a plan holds at most 24 of them:
# 1 (the goal) + 2 * 24 = 49.
MAX_ITEMS = 24
_LAYOUTS = ("%Y-%m-%dT%H:%M", "%Y-%m-%dT%H:%M:%S")


def parse_local(text: str, tz: ZoneInfo) -> datetime:
    """A local wall-clock time with an hour and no zone, in the person's zone."""
    for layout in _LAYOUTS:
        try:
            return datetime.strptime(text, layout).replace(tzinfo=tz)
        except (ValueError, TypeError):
            pass
    raise ValueError(f"{text!r} is not a local time: write YYYY-MM-DDTHH:MM with an hour and no zone")


def check(plan: dict, tz_name: str, now: datetime) -> list[str]:
    """Every problem in the plan, each naming the item. Empty means it is fit to try."""
    problems: list[str] = []
    add = problems.append
    tz = ZoneInfo(tz_name)
    now = now.astimezone(tz)

    goal = plan.get("goal") or {}
    tasks = plan.get("tasks") or []
    for key in ("events", "alert_before_minutes", "recurrence"):
        if key in plan or any(key in t for t in tasks):
            add(f"{key} is not part of a plan: events, reminders and repeats go in the calendar (manage-calendar), not the engine")

    def title(where: str, item: dict) -> None:
        if not 1 <= len(str(item.get("title") or "").strip()) <= 200:
            add(f"{where}: title must be 1-200 characters")
        if len(str(item.get("notes") or "")) > 2000:
            add(f"{where}: notes must be at most 2000 characters")

    title("goal", goal)
    ends = None
    if goal.get("ends_on"):
        try:
            last = date.fromisoformat(goal["ends_on"])
        except ValueError:
            add(f"goal: ends_on {goal['ends_on']!r} must be YYYY-MM-DD")
        else:
            if last < now.date():
                add(f"goal: ends_on {goal['ends_on']} is in the past (today is {now.date()})")
            ends = datetime.combine(last + timedelta(days=1), datetime.min.time(), tz)  # runs through its last day
    if not tasks:
        add("the plan has no tasks: give the goal at least one next action")
    if len(tasks) > MAX_ITEMS:
        add(f"too many tasks ({len(tasks)}): at most {MAX_ITEMS}, group small ones")

    def when(where: str, text: str) -> None:
        try:
            t = parse_local(text, tz)
        except ValueError as e:
            add(f"{where}: {e}")
            return
        if t < now:
            add(f"{where}: {text} is in the past (now is {now:%Y-%m-%dT%H:%M})")
        if ends is not None and t >= ends:
            add(f"{where}: {text} is after the goal ends ({goal['ends_on']})")

    def minutes(where: str, value) -> None:
        if value is not None and not (isinstance(value, int) and 1 <= value <= 1440):
            add(f"{where}: minutes must be 1-1440")

    for i, t in enumerate(tasks):
        where = f"tasks[{i}] {t.get('title', '')!r}"
        title(where, t)
        minutes(where, t.get("minutes"))
        if t.get("at"):
            when(where, t["at"])
    return problems


def _utc(text: str, tz: ZoneInfo) -> str:
    return parse_local(text, tz).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def build_operations(plan: dict, tz_name: str, new_id) -> tuple[list[dict], str]:
    """The batch for a checked plan, in the order the engine needs (the goal, then what serves it, then the links), and the goal's id.
    The engine stores a goal as an intention and joins each task to it with a `serves` link, so ids, links, UTC instants and
    the time zone are filled in here, not by the model."""
    tz = ZoneInfo(tz_name)
    goal = plan["goal"]
    goal_id = new_id()
    ops = [{"operation": "intentions_create", "input": _drop_empty({
        "id": goal_id, "title": goal["title"].strip(), "notes": goal.get("notes"), "ends_on": goal.get("ends_on")})}]
    serving: list[tuple[str, str]] = []   # (kind, id) of every task that serves the goal
    for t in plan.get("tasks") or []:
        item = {"id": new_id(), "title": t["title"].strip(), "notes": t.get("notes"), "minutes": t.get("minutes"),
                "is_priority": t.get("is_priority") or None}
        if t.get("at"):
            item.update(at=_utc(t["at"], tz))
        ops.append({"operation": "tasks_create", "input": _drop_empty(item)})
        serving.append(("task", item["id"]))
    for kind, item_id in serving:
        ops.append({"operation": "links_set", "input": {
            "from_kind": kind, "from_id": item_id, "relation": "serves", "to_kind": "intention", "to_id": goal_id}})
    return ops, goal_id


def _drop_empty(d: dict) -> dict:
    return {k: v for k, v in d.items() if v is not None and v != ""}


def facts(plan: dict, goal_id: str, undo_key: str, tz_name: str) -> dict:
    """What was made, in the words a reply needs: the goal and its tasks, with their local times."""
    def line(item: dict) -> dict:
        return {"title": item["title"].strip(), "when": item.get("at") or None}

    goal = plan["goal"]
    return {
        "ok": True, "undo_key": undo_key, "time_zone": tz_name,
        "goal": {"id": goal_id, "title": goal["title"].strip(), "ends_on": goal.get("ends_on")},
        "tasks": [line(t) for t in plan.get("tasks") or []],
    }
