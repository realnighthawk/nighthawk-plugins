## The plan file

Write the whole plan as JSON to `plan.json`. Its shape:

```
{
  "goal":   {"title": "...", "notes": "...", "ends_on": "YYYY-MM-DD"},
  "tasks":  [{"title": "...", "notes": "...", "at": "YYYY-MM-DDTHH:MM", "minutes": 20,
              "alert_before_minutes": 0, "is_priority": false,
              "recurrence": {"freq": "daily|weekly|monthly", "interval": 1, "weekdays": [1, 3]}}],
  "events": [{"title": "...", "notes": "...", "at": "YYYY-MM-DDTHH:MM", "minutes": 90, "alert_before_minutes": 60}]
}
```

Everything except `goal.title` and `tasks`/`events` (at least one) is optional. `weekdays` are 0 (Sunday) to 6, weekly
only. Do not write ids, links or time zones: the script adds them. A plan holds at most 24 tasks and events together.

The script checks the whole plan, tries it as a dry run, and only then creates it, all or nothing. If the plan has problems
it prints every one, naming the item, and nothing was created: fix `plan.json` and run it again.
