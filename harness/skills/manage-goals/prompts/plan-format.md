## The plan file

Write the whole plan as JSON to `plan.json`. Its shape:

```
{
  "goal":   {"title": "...", "notes": "...", "ends_on": "YYYY-MM-DD"},
  "tasks":  [{"title": "...", "notes": "...", "at": "YYYY-MM-DDTHH:MM", "minutes": 20,
              "is_priority": false}]
}
```

Everything except `goal.title` and at least one task is optional. A plan holds at most 24 tasks, and no events, alerts or
repeats (the check refuses them: they belong in the calendar). Do not write ids or links: the script adds them, and converts
the local wall-clock times to UTC instants for the engine.

The script checks the whole plan, tries it as a dry run, and only then creates it, all or nothing. If the plan has problems
it prints every one, naming the item, and nothing was created: fix `plan.json` and run it again.
