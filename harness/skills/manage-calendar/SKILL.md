---
name: manage-calendar
description: Puts the person's events, reminders and routines in their calendar, and changes or removes them there: "remind me to call Sam at 5", "dentist Thursday at 3", "every Monday at 9 send the report", "move the flight to Friday", "cancel the standup", "what is on tomorrow". Use for anything that happens at a time, repeats on a schedule, or should tell the person ahead of time. Not for a goal's tasks (manage-goals), and not for something you must do yourself later (the schedule and watch tools).
preload: life/settings_get
tools: life/settings_get, google-calendar, notion
---

# Managing the person's calendar

Events, reminders and routines live in the person's own calendar, not in the Life engine. You reach it through whatever
calendar tools are connected, the way you reach any hub tool: search with `discover_tools` (for example "create calendar
event", "list calendar events") and call what it returns, using the schema it advertises. Do not assume a product or a tool
name.

If `discover_tools` finds no calendar tool, there is nothing to do here: say the calendar is not connected and create
nothing. Do not record it in the Life engine, do not use `schedule` or `notify` to stand in for it, and do not use the
browser.

If you are running as a task, end with `finish_task`: `completed` with your report, `abandoned` when this is not this skill's
work, `impasse` when you cannot go on. Otherwise you reply.

## What each thing is

- An **event** happens at a time and the person shows up: a flight, a dinner, a meeting. It has a start and an end (or a
  length).
- A **reminder** is an event at the moment to be told, with a notification. "Remind me to call Sam at 5" is an event at
  17:00 with a notification at 0 minutes before. "Remind me an hour before the dentist" is a notification on the dentist's
  event, 60 minutes before: change that event, do not add another.
- A **routine** is an event that repeats, with a recurrence rule (daily, weekly on chosen days, monthly) and a notification
  if they want to be told.

## Which calendar

What you create goes on a calendar the person chooses, ideally one apart from their own events, so what you made can be told
from what they did and cleared without touching theirs. You never choose it for them.

- Before you create anything, find out which calendar to use. Recall whether they have told you (`recall` for the calendar
  they chose). If not, list their calendars with the connected tool (only ones they can write to) and ask with `ask` which
  one to use, presenting the list as choices, one per calendar by its name, with a line saying a separate calendar for the
  assistant keeps their own events apart, and wait for the answer.
- Remember the answer with `retain` and use it from then on without asking again, until they say to change it.
- Pass the chosen calendar's id on every create, change and delete. Do not create on any other calendar, their primary one
  included, unless that is the one they chose.
- Reading is wider: to say what is on, look at their primary calendar and the chosen one. Do not change or delete an event
  on any other calendar unless they ask you to, by name.

## Create

1. Get the time right. Times are the person's local wall-clock time; read their zone with `settings_get` (`time_zone`) and
   send the zone with the time. If they give no hour ("tomorrow", "in the morning"), ask for it; never guess.
2. Look before you write. List the events around that time on the chosen calendar and, for a repeat, search the title. If it
   already exists, change it instead of adding a copy: a retried call is not safe to repeat.
3. Create it with a clear title, the notification they asked for (none if they did not), the recurrence if it repeats, and
   anything they said that belongs in the notes. For something that serves one of their goals, put the goal's title in the
   notes ("For: Run a 10K"): a calendar event cannot be linked to a goal.
4. Say what you made in plain words: the title, the date and time in their zone, whether it repeats, and when it will tell
   them. If the tool refused or failed, say so and say what is not set; do not report it as made.

## Change, move, remove

Find the event first (search by title and day), then change that one. For a repeating event, say whether you changed one
occurrence or all of them, and ask if they did not say. Deleting is permanent in most calendars: say what you are about to
remove and remove only what they named. If several events match, ask which.

## Look at what is on

For "what is on tomorrow" list the events for that day in their zone and read them out in time order. Only report what the
tool returned.
