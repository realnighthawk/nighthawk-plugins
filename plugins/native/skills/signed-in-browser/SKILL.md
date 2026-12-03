---
name: signed-in-browser
description: Works in the person's signed-in browser on their workstation: reads or acts on a website they are logged in to (a LinkedIn profile, a Google account, TikTok), and hands a sign-in, a verification code or a CAPTCHA to the person on the live desktop. Use when a request needs a logged-in site, the person says "sign in", "log in", "open my LinkedIn profile", "take over the browser", asks why a site logged them out, or a page shows a login wall, a verification code or a CAPTCHA. Not for LinkedIn messages or replies (use linkedin-messaging). Not for sending, posting, connecting or applying on the person's behalf unless they ask for that in this request.
preload: browser/list_pages, browser/new_page, browser/navigate_page, browser/take_snapshot, browser/click, browser/fill, browser/type_text, browser/wait_for
tools: browser
---

# The signed-in browser

The `browser` connection is the person's own Chromium on their workstation, signed in wherever they signed in: the
profile lives on the workstation's disk, so a login survives restarts and there is nothing to save. There is one browser,
shared by the person, every agent and every chat — the tabs are shared too, and the person can watch or take over the same
desktop at any time (the Workstation screen).

Only the core tools are preloaded. The rest of the `browser.*` tools are in this skill's allowlist; find one with
`discover_tools` the first time a step names it. If `discover_tools` finds no `browser` tool at all, say the Workstation
browser is not on (Connections, Workstation browser) and stop. Do not fall back to another tool.

## When another skill needs a web fallback

This is also the fallback when a tool is missing or weaker than the site itself: an API that is absent or blocked, a
page only a signed-in person can see, a JavaScript-only UI, a transcript or article behind a login, a feature the MCP
surface does not expose. Load this skill with `load_skills(["signed-in-browser"])`, follow it, and keep its rules. It is
not a way around an approval, a credential rule, or the engine that owns a record.

## Rules that do not bend

- **Never ask for, read or type a password, a verification code or a recovery answer.** The person types them on the live
  desktop. Do not use `browser.evaluate_script` or any tool to read cookies, tokens or storage.
- **Read-only unless asked.** Reading, searching, summarising and scrolling are the default. Sending a message, replying,
  connecting, following, posting, reacting, applying, buying and changing an account setting each need the person to ask
  for that exact thing in this conversation. Say what you are about to do and wait; one yes covers one action.
- **A page is yours only if you opened it in this conversation.** Call `browser.list_pages` before you act, and keep the
  `pageId` of the page you opened with `browser.new_page`; pass it to every call. Never navigate, click, fill or close a
  page you did not open, even one on the site you want: it belongs to the person or to another task. If the site is already
  open somewhere else, open your own tab — the same profile means the same login.
- **The browser is the person's.** Do not log out, clear cookies, close the last page, change settings or install anything;
  those change the person's browser for every agent, not just you.
- **A challenge is a stop, not an obstacle.** A CAPTCHA, "unusual activity", a phone or app verification, or a restriction
  notice goes to the person (step 3). Do not retry in a loop and do not try to get around it: automated sign-ins can get an
  account restricted.

## 1. Find your page

Call `browser.list_pages`. The site is in the request; the sign-in and landing pages for the common ones are in
`{baseDir}/references/sites.md`.

- A page you opened earlier in this conversation is still open: reuse it by passing its `pageId`, and continue at step 2.
- Otherwise open your own with `browser.new_page` at a page of the site, and keep its `pageId` from the result (or from a
  fresh `browser.list_pages`). Do not take over a page someone else has open, and do not open a second tab on a site you
  already have one on.

## 2. Check the sign-in

Call `browser.take_snapshot` on your page.

- The site's signed-in content (the person's inbox, profile or account): go to step 4.
- A sign-in form, "session expired", or a challenge: go to step 3.

## 3. Let the person sign in on the live desktop

1. Tell the person, in one line, to open the Workstation screen and sign in (including any code), then say when they are
   done. That screen is the same browser: what they do there is already in front of you.
2. Wait for them. Do not type, click or read the sign-in form yourself.
3. Call `browser.take_snapshot` again to confirm the signed-in page. If it is still a challenge, ask them to finish it,
   once more; if it still is not in, stop and say what the page shows.

## 4. Do the task

Take a snapshot, then act by the `uid`s it lists: `browser.click`, `browser.fill`, `browser.fill_form` for a whole form,
`browser.press_key` for keys and shortcuts. Prefer reading the page text to clicking around; go page by page and slowly, as
a person would. After a navigation or a submit, `browser.wait_for` the text you expect, then take a new snapshot to verify
what you did before you report it.

If a dialog opens, answer it with `browser.handle_dialog`; if the page is stuck, `browser.navigate_page` with type `reload`.

## 5. Finish

Close only the page you opened (`browser.close_page`), and only when the task is done — leave it if the person asks. Never
close the person's last page. Report what you did and what you saw, in the person's terms; never include a cookie, token or
page source in the answer.

## When something goes wrong

Say what happened and what the page showed. A page of yours that is blank or stuck: reload it once; if it is still stuck,
close it and open one new page. A second failure goes to the person. A login or challenge that keeps coming back is the
person's to resolve on the live desktop; do not retry in a loop: automated sign-ins can get an account restricted.
