---
name: notebook-authoring
description: Authors content in an Archive workspace through its workspace tools — Docs, Notebooks, Tables and records, Decks, Canvases, File pages, diagrams and public links. Use when creating or editing pages, designing a table schema, building a deck or canvas, uploading files, publishing a shareable link, or when a workspace_* tool call returns a 409 conflict.
license: Apache-2.0
---

# Authoring in Archive

Archive is a workspace of **pages**. Every tool is `workspace_*` and every call
is scoped to one workspace by `spaceId`.

A client may put its own prefix in front of each tool name; match by the
`workspace_*` ending. If no such tool exists, Archive is not connected: say so
once and stop.

## Always start here

1. `workspace_list` → the `spaceId`. Nothing else works without it.
2. `workspace_search` before creating anything. Pages are cheap to create and
   tedious to merge; a near-duplicate is worse than an edit.
3. `workspace_list_pages` to see the tree you are adding to.

## Editing: name only what changes

`workspace_patch_page` is the **only** way to write a page after creating it.
Every edit is an op, and anything no op names keeps its value:

```
workspace_read_page  → version
workspace_patch_page → { version, ops: [ {"op":"update","id":"b17","checked":true} ] }
```

**Blocks**

| op | Shape |
|---|---|
| `insert` | `{"op":"insert","block":{...},"after"\|"before"\|"parentId":"<id>"}` |
| `update` | `{"op":"update","id":"<id>", …only the fields to change}` |
| `delete` | `{"op":"delete","id":"<id>","children":"cascade"\|"promote"}` |
| `move` | `{"op":"move","id":"<id>","after"\|"before"\|"parentId":"<id>"}` |

**The page**

| op | Shape |
|---|---|
| `setMeta` | `{"op":"setMeta","title":"…","emoji":"…","description":"…"}` |
| `setDefinition` | `{"op":"setDefinition","definition":{…}}` — table, deck and canvas layout |
| `setProperty` | `{"op":"setProperty","field":"status","value":"open"}` — one record field |
| `clearProperty` | `{"op":"clearProperty","field":"status"}` |

`update` and `setMeta` are partial. `delete` cascades to descendants unless you
ask to `promote` them, and `move` carries the whole subtree. An op naming a
block that does not exist fails the **entire** request — that is the signal
your read was stale, not something to work around.

Take `version` from `workspace_read_page`. A stale version returns **409**:
re-read, reapply, write again. Do not retry the same payload; it will fail
identically, and if it ever succeeds it means someone else's edit was
discarded.

**Two ops exist that you should almost never use.** `replaceBlocks` and
`setProperties` take the complete list, for an editor that genuinely holds the
whole page in memory. You do not. Re-serialising a page from memory drops
whatever you misremembered, silently, because a shorter array is still a valid
array — which is exactly what the targeted ops prevent.

`workspace_update_table_schema` (complete field map) and
`workspace_set_page_tags` (whole tag list) remain whole-list replacements, with
no patch equivalent.

## Choosing the page type

`workspace_create_page` takes a `preset`:

| preset | use it for | notes |
|---|---|---|
| `doc` | prose, notes, specs, anything written | the default choice |
| `notebook` | a container for other pages | the folder of this system |
| `table` | repeated records with the same fields | schema lives here |
| `record` | one row of a table | **must** be parented to a table |
| `spatial` | decks and canvases | set `mode: "deck"` or `"canvas"` |
| `file` | an uploaded file | create the page first, then upload |

Reach for a **table** the moment you are writing the same shape more than
twice. A doc with a hand-maintained list of statuses is a table that has not
been created yet — tables get typed values and record pages for free.

There is no external data integration. Every dataset is local pages; embeds
render content you cannot filter or sort. If a task needs live data from an
outside API, say so rather than implying a table can fetch it.

Use **notebook** for structure and `parentId` to nest. Use `workspace_move_page`
to reorganise rather than deleting and recreating, which loses history.

## Blocks

Blocks are a flat array; nesting comes from `parentId`, up to eight levels.
Give each block a stable `id` and keep it across edits so history stays
meaningful.

Kinds: `paragraph`, `heading`, `heading2`, `heading3`, `bullet`, `numbered`,
`checkbox`, `quote`, `callout`, `code`, `divider`, `toggle`, `table`,
`bookmark`, `table-of-contents`, `view`, `file`, `pagelink`, `row`, `column`,
`video-embed`, `audio-embed`, `web-embed`, `diagram`, `equation`, `excalidraw`.

**Preserve kinds you do not recognise.** The block contract is versioned and
additive. If a page contains a block kind you do not understand, pass it
through untouched — dropping it destroys content.

Columns are `row` blocks containing `column` children; set `columnWidth` and
the siblings adjust.

Link pages with a `pagelink` block (`pageId`) rather than pasting a URL — links
survive moves and renames, and show up in the target's backlinks.

## Diagrams

A `diagram` block holds **Mermaid source in `text`**. Prefer it over prose for
anything made of parts and connections.

- Reveal in steps: a line like `%% step: idA, subgraphB`
- Animate an edge: `e1@{ animate: true }`
- Link a node to a page: `click A "/pages/<pageId>"`
- Colour a node: append `:::accent`, `sand`, `sage`, `sky`, `rose`, `muted`, or
  `ghost`. Shapes already self-colour (databases sage, decisions sand, circles
  accent), so add colour only to carry meaning — and reserve `accent` for the
  single node that matters most.

Use `equation` for LaTeX, `excalidraw` for a freehand scene, and a `file` block
with SVG or HTML only when the exact rendering matters. A deck slide with
layout `diagram` also holds Mermaid in `text`.

## Tables and records

1. `workspace_create_page` with `preset: "table"`.
2. `workspace_update_table_schema` with the **complete** `fields` map, e.g.
   `{"status": "status", "done": "checkbox", "owner": "relation"}`.
3. `workspace_create_page` with `preset: "record"` and `parentId` = the table.
4. `workspace_read_table` to read schema plus active records.

To change one field, use `workspace_change_table_field` — it renames, retypes,
or removes transactionally. **A retype or removal clears that field's values.**
Say so before doing it; it is not recoverable from the table itself.

## Files

Create the File page first, then `workspace_upload_file` with standard Base64
and a bare filename (no directories). The limit is **8 MiB after decoding** —
check before encoding, since Base64 inflates by ~33%. Upload replaces the
page's current file.

## Publishing

`workspace_publish_page` returns a live `/p/<slug>` link for a Doc, Notebook,
Table, Deck, or Canvas. `workspace_unpublish_page` revokes it.

Treat a published link as **permanent**. Revoking removes the link, but
anything already fetched is already out, and republishing after an unpublish
mints a *new* URL — anyone holding the old one loses access silently. Confirm
with the user before publishing anything, and say plainly that the page becomes
readable by anyone with the link, no sign-in.

Published pages omit private attachments, speaker notes, and live-data views by
design. Do not expect them to render the same as the authenticated view.

## Limits worth knowing before you compose

| Limit | Value |
|---|---|
| Document save | 256 KiB of JSON |
| Attachment | 8 MiB after Base64 decode |
| Diagram / equation source | 10,000 bytes |
| Whiteboard scene | 64 KiB, 1,000 elements |
| Chat message | 4,000 bytes |
| Search results | 50 per query, with a `more` flag |

A long page will hit the 256 KiB save limit before it hits any block count.
Split into a notebook of child pages instead of growing one page indefinitely.

## Roles

Owner manages membership and publishing, editor changes content, viewer reads.
Member and invitation tools require **owner**. If a call fails on permissions,
report which role is needed rather than retrying.

## Working well

- Read before you write, always. Every mutation needs a current `version`.
- Prefer one considered page over several thin ones.
- Set `title` and `emoji` — they are how pages are found in the tree.
- Use `workspace_read_changes` with a cursor to follow edits instead of
  re-reading the whole workspace on a timer.
- `workspace_set_page_archived` instead of deleting; archiving is reversible
  and keeps links and history intact.

See `reference/tools.md` for all 40 tools and `reference/blocks.md` for the
full block field list.
