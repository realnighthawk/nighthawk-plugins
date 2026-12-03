## The model, in the person's words

- A **goal** is an outcome, which the engine stores as an *intention* and whose tools are named `intentions_*` ("run a 10K by March", "the kitchen renovation, June 3-10"). Give it an end date if it finishes;
  leave it open if it does not.
- A **task** waits for someone to do it. A time on it is a deadline or a cue ("call Sam at 5"), not an appointment.
- An **event**, a **reminder** and a **routine** are the person's calendar, handled by `manage-calendar`: they are not tasks
  and the engine does not hold them. A goal's dated events (a flight, a dinner) and its repeating habits go there, after the
  goal is set up, with the goal's title in their notes; they cannot be linked to the goal.
- A task serves a goal through a `serves` link (`links_set`); the script makes the links for you. Never copy one into the goal.
