## Design it

- **Goal.** `title` is the outcome in their words; `notes` holds short reminders for the whole thing ("take the coolers",
  "check the weather"); `ends_on` if it finishes.
- **Tasks.** Small and concrete, so there is always a next action. Give each an `at` (deadline or cue) when one matters.
  Time it relative to the end date the way a sensible person would: for a move, book the van weeks ahead, confirm the keys
  the day before, pack the day before. Use `minutes` for how long it takes.
- **Events and repeats.** Things fixed in time (flights, hotel check-in, the dinner itself) and habits that serve the goal
  (a weekly long run) are not in the plan. After it is applied, create them with `manage-calendar`.
- **Your own follow-ups.** A reminder for yourself is not a task here: use `schedule` (a time) or `watch` (an event), with the
  job itself as the objective. It wakes this conversation.
- **Times** are the person's local wall-clock time, `YYYY-MM-DDTHH:MM`, always with an hour and no zone. If they give a vague
  time ("tomorrow", "in the morning") with no hour, ask for the hour rather than guessing. The script converts to their zone.
