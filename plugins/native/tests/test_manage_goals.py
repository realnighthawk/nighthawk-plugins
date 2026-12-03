import json
import sys
import types
from datetime import datetime, timezone

import goalplan
import pytest

NOW = datetime(2026, 10, 24, 12, 0, tzinfo=timezone.utc)
TZ = "America/Los_Angeles"  # UTC-7 in October


def plan(**over):
    p = {"goal": {"title": "Run a 10K", "ends_on": "2026-12-20"},
         "tasks": [{"title": "Buy shoes", "at": "2026-10-30T18:00"}]}
    p.update(over)
    return p


def ids():
    n = iter(range(1, 100))
    return lambda: f"id-{next(n)}"


def test_a_good_plan_has_no_problems():
    assert goalplan.check(plan(), TZ, NOW) == []


def test_every_problem_is_found_in_one_pass():
    bad = plan(goal={"title": "", "ends_on": "2026-10-01"},
               tasks=[{"title": "x" * 201, "at": "2026-10-30"}, {"title": "Late", "at": "2027-01-05T09:00"},
                      {"title": "Past", "at": "2026-10-20T09:00"}, {"title": "Odd", "at": "2026-11-01T09:00", "minutes": 0}])
    out = goalplan.check(bad, TZ, NOW)
    text = "\n".join(out)
    for want in ("goal: title", "ends_on 2026-10-01 is in the past", "tasks[0]", "not a local time", "is in the past",
                 "minutes must be 1-1440"):
        assert want in text, (want, out)
    assert len(out) >= 5


def test_a_time_after_the_goal_ends_is_refused():
    out = goalplan.check(plan(tasks=[{"title": "Too late", "at": "2026-12-21T09:00"}]), TZ, NOW)
    assert any("after the goal ends" in p for p in out)
    assert goalplan.check(plan(tasks=[{"title": "Last day", "at": "2026-12-20T23:00"}]), TZ, NOW) == []


def test_events_reminders_and_repeats_belong_to_the_calendar():
    for over in ({"events": [{"title": "Race", "at": "2026-12-20T09:00"}]},
                 {"tasks": [{"title": "Run", "at": "2026-10-26T06:30", "recurrence": {"freq": "daily"}}]},
                 {"tasks": [{"title": "x", "alert_before_minutes": 5}]}):
        out = goalplan.check(plan(**over), TZ, NOW)
        assert any("is not part of a plan" in p for p in out), (over, out)


def test_a_plan_with_nothing_to_do_is_refused():
    out = goalplan.check(plan(tasks=[]), TZ, NOW)
    assert any("no tasks" in p for p in out)


# What the Life engine accepts in a batch (life-engine/internal/engine/batch.go, `batchable`): creates only.
BATCHABLE = {"intentions_create", "commitments_create", "states_create", "activities_record", "links_set", "tasks_create"}


def test_the_batch_has_ids_links_and_utc_instants():
    p = plan(tasks=[{"title": "Drink water", "at": "2026-10-26T08:00"}])
    ops, goal_id = goalplan.build_operations(p, TZ, ids())
    # the goal is an intention, what serves it follows, and each task is joined to it by a `serves` link
    assert [o["operation"] for o in ops] == ["intentions_create", "tasks_create", "links_set"]
    assert all(o["operation"] in BATCHABLE for o in ops)
    goal, task, link_task = (o["input"] for o in ops)
    assert goal["id"] == goal_id == "id-1" and goal["ends_on"] == "2026-12-20"
    assert "goal_id" not in task   # the engine has no such field any more
    assert task["at"] == "2026-10-26T15:00:00Z"
    assert "alert_before_minutes" not in task and "recurrence" not in task
    assert link_task == {"from_kind": "task", "from_id": task["id"], "relation": "serves", "to_kind": "intention", "to_id": goal_id}
    assert "notes" not in task and "is_priority" not in task  # empty fields are not sent


def test_a_plan_fits_one_batch_of_at_most_fifty_operations():
    many = [{"title": f"task {i}"} for i in range(goalplan.MAX_ITEMS)]
    ops, _ = goalplan.build_operations(plan(tasks=many), TZ, ids())
    assert len(ops) == 1 + 2 * goalplan.MAX_ITEMS <= 50
    problems = goalplan.check(plan(tasks=many + [{"title": "one too many"}]), TZ, NOW)
    assert any("too many tasks" in p and str(goalplan.MAX_ITEMS) in p for p in problems)


def test_the_facts_carry_what_a_reply_needs():
    f = goalplan.facts(plan(), "g1", "k1", TZ)
    assert f["ok"] and f["undo_key"] == "k1" and f["goal"]["id"] == "g1"
    assert f["tasks"][0] == {"title": "Buy shoes", "when": "2026-10-30T18:00"}
    assert "events" not in f
