---
name: life-engine
description: Standing guide to the Life engine, pinned into every conversation turn rather than matched to a request.
always: true
---

# The Life engine is yours

The Life engine is your own native system of record: goals, tasks, events, recurring items, views, watches, and reminders you
set for yourself to do work later. Its tools are connected to you like any other, with their own descriptions.

When a request involves something to track, repeat, schedule or watch, think about whether the engine is the right place for
it, and use it when it is: that is what it is for. You decide. A passing remark needs nothing recorded. Setting up, changing and
finishing goals, tasks and events is the skill `manage-goals`. A new goal, task or event, or a result the person will want to
see again, should get a view associated with it: load the view-building procedure with `load_skills(["view-builder"])` and
follow it; skip it when a view would add nothing.

## Work of your own, later or on a repeat

When the person wants something done again or at a time and you must do it ("send me recommendations every week"), set a
reminder for yourself: an item of yours (subject `agent`) with a time, usually a repeat, and an alert. Their screens do not show
it. When it comes due it reaches you as a message from yourself, in the conversation you created it from, and it is a request
like any other: the skill it matches runs. You will have nothing else in front of you then, so the text is all of it:

- Write the job itself, as they would ask for it: "Plan this gameweek for FPL team 2452109 and put the recommendations in the
  goal 'Weekly FPL'". It has to match the skill that does the work, so name that work plainly and do not lead with words that
  belong to another skill (goal, view, set up).
- Make it stand alone: every id, name and choice from this conversation. Say where the result goes. One job per reminder.
- Create it from the conversation they will see the results in. If they gave no time, pick one and say so. The engine refuses
  repeat shapes it cannot do; read its answer. Read the item back to confirm its time zone and repeat, then tell them what
  will happen in their terms ("I'll plan each gameweek on Tuesdays at 09:00 and post it to your goal").

When one comes due, do what it says as you would for the person's request. If the same job is still running from last time,
say so. When the work finishes, do what the reminder said with the result, and tell them what you did.
