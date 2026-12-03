---
name: linkedin-messaging
description: Drafts, checks or sends a LinkedIn message in the person's signed-in browser — finds a conversation by name, reads the thread, and leaves the reply in the message box for review. Use when the person asks to reply to or draft a LinkedIn message, check whether a LinkedIn message went out, review their LinkedIn conversations, or go through their LinkedIn inbox. Not for LinkedIn posts, connection requests, profile changes or non-LinkedIn messages. Never sends unless the person asked for that exact message in this request.
preload: browser/list_pages, browser/new_page, browser/take_snapshot, browser/click, browser/type_text, browser/wait_for
tools: browser
---

# LinkedIn messages

Drafting is the default. Sending is an action the person must ask for in this request; a request to "reply", "message",
"draft" or "go through my inbox" produces drafts, not sends.

The `signed-in-browser` skill owns the browser, page ownership, sign-in, approval and no-credential rules. Load it first
(`load_skills(["signed-in-browser"])`) and keep every rule in it. If a conversation refuses that long procedure, this is
work for a task: start one with `skills=["signed-in-browser", "linkedin-messaging"]` and follow this procedure there.

## 1. Open the messaging page

Call `browser.list_pages`. Reuse a page you opened in this conversation, or open your own with
`browser.new_page` at `https://www.linkedin.com/messaging/`. Keep its `pageId` and pass it to every call. Take a
`browser.take_snapshot`.

- A sign-in form, "session expired" or a challenge is a stop: follow `signed-in-browser` step 3, do not try to get past
  it.
- The conversation list is the page's left column. Say which account/page you are looking at in one line.

## 2. Find the conversation

The request names a person, a company or a thread URL.

- A thread URL: `browser.navigate_page` to it on your page.
- A name: use the page's conversation search or scan the visible list; click the thread whose title matches the name
  exactly. Confirm from the thread header and the last messages that it is the right person.
- No match: say which threads you see and ask. Do not guess a recipient. Two threads for the same name: ask which one.
- The person is not in the visible list: use LinkedIn's conversation search once; if it still is not there, say so. Do not
  use "Load more conversations" as a substitute for a search loop.

## 3. Read before writing

Take a snapshot of the thread and read its last few messages. Note:

- the last message and who sent it (the person, or the other party);
- what the thread is about, in one sentence;
- anything the person already said in this request that the draft must reflect.

If the last message is already the text the person wants sent, go to step 5 or 6 (verify), and do not type it again.

## 4. Draft (the default)

1. Click the message composer at the bottom of the thread, then type the requested text with `browser.type_text`. On the
   current LinkedIn web UI the composer is the `contenteditable` element with class `msg-form__contenteditable`; find it
   from the snapshot's `uid` rather than hard-coding one. The selectors and the exact draft/send checks are in
   `{baseDir}/references/linkedin-ui.md`.
2. Take a snapshot and verify the composer shows a character-exact match to what was asked. Fix it or stop; do not report
   a draft that is not in the box. Do not use `browser.evaluate_script` to read or set the composer.
3. Do **not** press Enter or the Send button. Leave the text in the composer.
4. Report: the thread, the exact draft, that it is in the composer and unsent, and the thread URL. The person will review
   and send it.

If the requested text is long, type it in one pass and verify once; do not retype it line by line. If LinkedIn shows a
"saved draft" or the composer clears, say what the page shows and stop.

## 5. Send (only when the person asked for this exact message)

A request to send must name the message or say "send it" after a draft was shown. One yes covers one send.

1. Type the exact text as in step 4 and verify the composer.
2. Click Send once, then `browser.wait_for` the new message to appear.
3. Take a snapshot of the thread again. The exact message must appear as the last outgoing message. If it does, report
   the thread, the exact last message and that it is sent.
4. If it does not appear, report **unverified**, quote the last visible message and what the page shows. Do not click Send
   again in a loop; a repeated send is a duplicate message to a real person.

## 6. Check whether a message went out

The person asks whether a specific text was sent.

1. Open the named thread and read the last messages.
2. Search the thread for the exact text (the page's own search when available; otherwise read the visible history).
3. Report **present** with where it appears (last message, or earlier), or **absent** with the exact last message. Do not
   send anything to make it true unless the person separately asks for that.

## 7. Review conversations in bulk

The person asks to go through their inbox or recent conversations.

1. Work through the visible recent conversations, one at a time. For each, open it, read the last message, and decide
   whether it is inbound and needs a reply.
2. For each one that needs a reply, draft the response per step 4 and leave it in that thread's composer, then go back to
   the list. Do not send anything.
3. Report a list: the person, a one-line summary of their message, the draft, and whether the composer now holds it.
   Keep each draft short enough to review; do not invent facts the thread does not contain.
4. A scan never sends, and one scan never sends to several people. If the person wants a batch sent, they must say so per
   message after reviewing the drafts.

## 8. Stop cleanly

Close only the page you opened with `browser.close_page`, and only when the task is done; never close the person's last
page, and leave the page if they ask. Report the thread URL and the exact last message or draft. Never include cookies,
tokens or page source in the answer.

## When something goes wrong

- A login wall, CAPTCHA, restriction notice or "unusual activity": stop and hand it to the person through
  `signed-in-browser`; do not retry.
- `approval_required`: the person approves it on the browser's dashboard; say so and wait.
- The composer or Send button is not where the reference says: take a new snapshot and tell the person what the page
  shows. Do not use `browser.evaluate_script` to read or set the composer.
- A message was sent but you cannot verify it: say **unverified**, quote the last visible message, and let the person
  check. Never claim a send you did not see.
