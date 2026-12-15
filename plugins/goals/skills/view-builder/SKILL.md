---
name: view-builder
description: Builds, revises, opens or removes Life Engine artifacts, the screens the person looks at — documents, decks, live app screens, reports, plans, and live trackers or lists backed by an app. Use for reusable documents, decks, app screens, a tracker or a checklist, and for requests to open, link, delete or discuss a saved artifact. Not for one-off answers, quick lookups or brainstorming (reply in chat), and not for rendering arbitrary files, images or code.
preload: life/artifacts_list, life/templates_get
tools: life
---

# Building artifacts

An artifact is a screen the person opens in the app: `{template, params, sources}`. The template is a whole screen the app
draws; params fill its slots; sources say where its data comes from. The engine stores no markup or code; the app calculates.

| Template | For | Data |
|---|---|---|
| `document` | A plan, report, booking or reference, as Markdown pages | none |
| `deck` | The same, one page at a time | none |
| `board` | A screen of typed snapshot components: tiles, moves, watch, timeline, callouts, facts, table, bars, chart, progress, details, links | none |
| `app` | A live visual screen backed by one app: heatmap, series, bars | an app endpoint |
| `collection` | A list of records the person acts on, with per-row actions | an app endpoint |
| `tracker` | One measurement over time, an optional target and a log form | an app endpoint |

Build when the output will be used again; otherwise answer in chat. Build: a plan/report/booking/reference they
return to (a board when they act on it), data that changes and they act on it (tracker/collection, app-backed), a deck,
document, app screen or checklist, something too long for chat, or an artifact to open/revise. Answer: a question,
one fact, brainstorming (offer to save it as a document). A collection or tracker with no app is a project: confirm first.
Do not build unprompted.

Look in the Library first: `life__artifacts_list` (filter `agent_id`, page with `limit`/`offset`), `life__artifacts_get`
for one. Revise an existing artifact instead of duplicating; if two overlap, say which you keep.

Before composing, call `life__templates_get`: the params schema, an example, the source contract and `clients`. Use `life__artifacts_create` with a title, the exact template id, params and sources; the engine names the
wrong path and you fix it.

- Documents/decks: Markdown for prose and static tables, short `text` for a summary, `link` for an existing item; one page
  per slide. Never present a changing number as current; use a tracker. Do not create a goal or task just to hold a draft.
- Boards: read `life__templates_get` for the components and limits. Header: `headline`, `eyebrow`, `subline`. Components:
  `stats` (4 tiles), `moves`, `watch`, `steps`, `callout`, `facts`, `table`, `bars`, `chart`, `progress`, `details`,
  `links`. Icons from `check swap star alert clock calendar trend_up trend_down target shield bolt flag pin money user
  trophy heart`; tones `neutral good warn risk`. Every component is a snapshot; text slots are short; ids are lowercase
  with underscores.
- Apps: `app` supports `heatmap`, `series`, `bars`; each names a dataset. The source returns `{"datasets":[...]}`. Default
  queries to one day; bound windows, timezone, scope and limit; filters go in the `life-app://` URL, not client code.
- Collections/trackers: the data lives in an app the agent builds and deploys; the artifact names it
  `life-app://<app>/<path>` (the router reaches `/apps/<app>/<path>`). A row action or log form is a path on the same app.
  The app answers the template's data contract (`{"items":[...]}` / `{"points":[...]}`) and does every sum. No app yet:
  confirm, then build it. Never fake a live tracker with a document.
- Numbers the person gives: record with `life__activities_record` (`kind: "measurement"`, their words, `occurred_at`
  now) and, for a goal, link with `life__links_set` (`relation: "evidences"`). Only what they said.

Tags: a few specific topics; on update omit to keep, `[]` to clear. Creator comes from context; never send `agent_id`.

Link: `life-artifact://ARTIFACT_ID` (resolved by `life__artifacts_get`); on clients without a viewer give the title and id.

Write discipline: reuse the idempotency key on a retry, a new one per edit; read before update and pass `expected_version`;
re-send the full template/params/sources, not a patch; delete only on an explicit request (`life__artifacts_delete` with
`expected_version`) — prefer update; the app stays.
