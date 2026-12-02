# LinkedIn messaging UI — notes that outlive a selector change

The messaging page is `https://www.linkedin.com/messaging/`. The left column is the conversation list; the right panel is
the open thread. Both are React views, so a `uid` from one snapshot is not valid after a navigation or a re-render: take
a new snapshot after every action that changes the page.

## The composer and the Send button

- The composer is the `contenteditable` element with class `msg-form__contenteditable`. Its placeholder is
  "Write a message…". Click it with `browser.click`, then type with `browser.type_text`; do not use
  `browser.evaluate_script` to set its text — LinkedIn ignores text that did not arrive as keystrokes.
- The Send button is beside the composer and is disabled until the composer has content. On the current web UI it is
  labelled "Send"; identify it from the snapshot, not from a fixed uid.
- Pressing Enter sends in the current UI. **Do not press Enter** unless the person asked to send. Leave the draft in the
  composer.

## Draft verification

Take a snapshot after typing and compare the composer's text character by character with the requested text. The draft is
confirmed only when:

- the composer holds the exact text, and
- the thread is the named person's (check the header), and
- no send has happened.

If the composer shows a different text, correct it and verify again; if it still differs, stop and say what it shows.

## Send verification

After one Send click:

1. Take a snapshot of the thread and find the last outgoing message. It must be the exact text.
2. If it is, it is sent; report the thread and the exact last message.
3. If the last outgoing message is different, or the snapshot still shows the composer with the text, report
   **unverified**. Do not click Send again: a second click can duplicate a real message.

## Finding a conversation

- The page's conversation search filters the list by name; use it before scrolling.
- The list virtualizes long histories; "Load more conversations" at the bottom loads older threads. Use it when the person
  asks for a recent batch, not as a retry loop for a missing name.
- A thread's header shows the person or group name. Confirm it before typing; two contacts can share a display name.
- A thread URL opens that thread directly and is the most reliable way back to a conversation.
