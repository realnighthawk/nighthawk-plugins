## Design it

- **Goal.** `title` is the outcome in their words; `notes` holds short reminders for the whole thing ("take the coolers",
  "check the weather"); `ends_on` if it finishes.
- **Tasks.** Small and concrete, so there is always a next action. Give each an `at` (deadline or cue) when one matters.
  Time it relative to the end date the way a sensible person would: for a move, book the van weeks ahead, confirm the keys
  the day before, pack the day before. Use `minutes` for how long it takes.
- **Events.** Things fixed in time: flights, hotel check-in, the dinner itself. Give each `at`, `minutes`, and an alert
  (`alert_before_minutes`) only where being told ahead helps.
- **Repeats.** A habit that serves the goal is a task with `recurrence` (daily, weekly on chosen weekdays, or monthly).
  Keep its alert on the same day as its time.
- **Your own follow-ups.** If you will need to check back or act later, make a task of your own with `tasks_create`
  (`subject: "agent"`, an `at`, `alert_before_minutes: 0`, what you will do in the title and notes). It wakes this
  conversation. Do not use it for anything the person should see.
- **Times** are the person's local wall-clock time, `YYYY-MM-DDTHH:MM`, always with an hour and no zone. If they give a vague
  time ("tomorrow", "in the morning") with no hour, ask for the hour rather than guessing. The script converts to their zone.
