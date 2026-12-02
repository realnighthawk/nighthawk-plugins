## The model, in the person's words

- A **goal** is an outcome, which the engine stores as an *intention* and whose tools are named `intentions_*` ("run a 10K by March", "the kitchen renovation, June 3-10"). Give it an end date if it finishes;
  leave it open if it does not.
- A **task** waits for someone to do it. A time on it is a deadline or a cue ("call Sam at 5"), not an appointment.
- An **event** happens at a time whether or not anyone acts, and the person shows up (a flight, a dinner, a meeting).
- A **reminder** is not a thing of its own: it is a task or event with an alert (`alert_before_minutes`; 0 means at the time).
- A **routine or habit** is a task that repeats (`recurrence`). Give it an alert if they want to be told.
- A task or event serves a goal through a `serves` link (`links_set`); the script makes the links for you. Never copy one into the goal.
