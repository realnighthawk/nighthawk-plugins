---
name: manage-goals
description: Sets up and manages the person's goals, habits and tasks: starting a goal such as "run a 10K by March", "lose 5 kg", "learn Spanish", "save for a deposit" or "organise the move" together with the tasks that serve it, or adding a single task; editing, completing, archiving, restoring or undoing what exists; recording a measurement or progress. Use when the person says something they want to achieve, a project or habit to start, or asks to change, complete or measure something already set up.
preload: life/intentions_list, life/tasks_list
tools: life, finance/series_catalog, finance/series_get
---

# Managing goals

Everything here is the person's own record: it can be edited and undone, so make the change and tell them what you did. Only the
two listing tools are preloaded; find any other Life tool you need (create, update, complete, link, undo) with
`discover_tools` before its first use. If `intentions_list` is not among your tools, goal tracking is not connected: say so
plainly and create nothing. The browser is not a substitute for the engine's writes; it may read a page the request needs,
under `signed-in-browser`, but the goal or task is created only through the engine.

If you are running as a task, end with `finish_task`: `completed` with your report, `abandoned` when this is not this skill's
work, `impasse` when you cannot go on. Otherwise you reply.

## When the engine is the right place

The Life engine is the person's own system of record: goals, tasks and the artifacts that show them. When a request involves
something to track, use the engine. Events, reminders and routines are the person's calendar, not the engine: use the
`manage-calendar` skill for them. A passing remark needs nothing recorded. A result the person will want to look at again
(a plan, a report, a tracker) can be shown as an artifact: use the `view-builder` skill when it is available; skip it when
an artifact would add nothing.

### Work of your own, later or on a repeat

When the person wants something done again or at a time and you must do it ("send me recommendations every week"), wake
yourself with the `schedule` tool; for something you must do when an event happens, use `watch`. Do not keep your own work
in the engine: the engine holds only the person's goals and tasks. When the wake fires you read its objective as a message
from yourself, in the conversation you set it from, and it is a request like any other. You will have nothing else in front
of you then, so write the job itself as they would ask for it ("Plan this gameweek for FPL team 2452109 and put the
recommendations in the goal 'Weekly FPL'"), name that work plainly so it matches the skill that does it, make it stand alone
(every id, name and choice from this conversation) and say where the result goes. One job per wake. If they gave no time,
pick one and say so, then tell them what will happen in their terms ("I'll plan each gameweek on Tuesdays at 09:00 and post
it to your goal").

{{include prompts/concepts.md}}

## 1. Which mode?

- **A goal** is an outcome with parts or a time frame: "run a 10K by March", "organise the move", "host a dinner". Create
  the goal and the tasks that serve it. Its events, reminders and repeats go in the calendar (`manage-calendar`).
- **A single task** is not a goal: "buy milk" is a task. Create or change it directly, without a goal. "Remind me to call
  Sam at 5", a meeting or a repeat is the calendar (`manage-calendar`), not a task.
- **A change** is anything already set up: edit, complete, archive, restore, delete or undo it.
- A trip or travel plan is `travel-planner`. A spending limit is a budget, not this. A passing wish is not one yet: answer
  them and offer.

## 2. See what exists

Call `intentions_list` and `tasks_list` together. If a goal they already have looks like this one, ask with `ask` whether
to change that goal (name it) or create a new one, and wait for the answer. If a task they already have serves the new goal,
link it with `links_set` after the setup (the task `serves` the goal, which the engine stores as an intention); a link is a
change, not a creation.

## 3. Create a goal

### 3a. Have enough

You need the outcome, the time frame if it has one (an end date or the dates that matter), and for a trip the dates and
place. Ask for what is missing with `ask`, one thing at a time, and only what would change what you build. Never invent a
fact. Write what you have to `brief.md` in your working directory: the outcome, the time frame, dates and place, and
anything the person said that shapes the plan.

### 3b. Build the plan

Write the plan as JSON to `plan.json` in your working directory.

{{include prompts/design.md}}

{{include prompts/plan-format.md}}

### 3c. Apply it

Call `goal_submit.submit("plan.json")` from `run_code` (`import goal_submit`). It checks the whole plan, tries it, and creates it all or nothing, and
returns every problem if the plan is not valid (`ok` is false): fix `plan.json` and call it again. On success it writes `result.json`, the
receipt: what was created, and the `undo_key`. Do not report the setup as made until it succeeds.

## 4. Create a single task

Use `tasks_create` for something to do: a time is a deadline or a cue. Link it to a goal with `links_set` (`from_kind` task,
relation `serves`, `to_kind` intention) when it serves one; otherwise leave it unlinked. Every direct create or link call takes
a fresh `idempotency_key`. Do not create a goal for a single task. A meeting, a reminder or a repeat is not a task: use
`manage-calendar`.

## 5. Change what exists

Edit, do not start over. Every direct write takes a fresh `idempotency_key`; an edit, completion or archive also needs the
version you last read (`expected_version`). An update replaces the record's fields, so read the record first (from
`intentions_list`/`tasks_list`, or the matching `*_get`), then send every field you want kept, including `title`, along with
the change: `intentions_update`, `tasks_update`.

Use the tool that matches what they said: `tasks_complete` for done (a repeating task completes one occurrence: name it with
`at`; an agent task takes `result`), `intentions_archive`/`intentions_restore` to put a goal away or bring it back, and the
delete/restore tools when they want something gone (it can be restored). When a date moves (a deadline), look at what depends
on it with `links_list` for the goal (`kind` intention) and move those too, telling the person what you changed; ask first if
it is not obvious.

If the request is ambiguous ("clear them all" after a list), ask which records they mean before changing anything. Archive is
reversible; delete is restorable; still say what you are about to change.

To take back a whole setup, call `batch_undo` with a fresh `idempotency_key` and `batch_key` set to the `Undo key` from the
report that set it up (find it in the task list, or `recall`).

## 6. Progress

When they tell you a measurement ("I'm 81.5 today"), record what they said with `activities_record` (a fresh
`idempotency_key`, `kind: "measurement"`, `text` in their words, `occurred_at` now) and tie it to the goal with `links_set`
(`from_kind: "activity"`, `relation: "evidences"`, `to_kind: "intention"`). If a tracker artifact's app takes logged values,
`view-builder` says how to use it. Only record what they said.

## 7. Surface it

If a goal or change should be seen again, load `view-builder` with `load_skills(["view-builder"])` and follow it for that
goal or task. This skill changes the records; `view-builder` builds the artifact.

## 8. Tell the person

{{include prompts/reply.md}}

Include the undo key in your report, on its own line as `Undo key: <key>`, so the whole setup can be taken back.
