---
name: notebook-authoring
description: Author Archive pages using workspace_* MCP tools. Use for Docs, Notebooks, Tables, records, Dashboards, Decks, Canvases, charts, SVG, files, publishing or write conflicts.
license: Apache-2.0
---

# Archive authoring

Supply content, data bindings, order and intended actions. Let Archive choose
layout and styling. Prefer native components over markup. Reuse sources; never
invent data. Use only options supported by the connected MCP server.

1. Reuse known IDs. If needed, `workspace_list` gives `spaceId`. Search before
   creating a duplicate; list the whole tree only for hierarchy work.
2. Read the minimum needed. `workspace_read_page` takes `pageId` and
   `select:"meta"` (version), `select:"outline"` (find IDs), `ids:["a"]` or
   `section:"heading-id"`. For `workspace_read_table` (`pageId`) or
   `workspace_read_provider_sources` (`sourceId`), start with `select:"schema"`.
   Sample with `fields` and `limit`; calculate with `aggregate`, `field`, `group`
   and `where`. Never use a sample as a total.
3. `workspace_create_page`: `preset` doc, notebook, table, record (table
   `parentId`), file or spatial. For spatial use `mode` dashboard, deck or canvas
   and `definition` with `panels`, `slides` or `cards`. Omit coordinates and sizes.
   Plain Doc: split `text` at blank lines. Batch rows in one `record` call with
   `records:[{title,properties},…]` (1–200, atomic). Request `returnIds` only if needed.
4. `workspace_patch_page` with `spaceId`, `pageId`, current `version` and `ops`:
   `[{"op":"updatePanel","id":"held","title":"Blocked"}]`. Use `update` for
   blocks, `updateCard`, `updateSlide`, `updateView` for layout items, `setProperty`
   for a record field. On 409 re-read and reapply. Never replace a whole collection
   from a partial read. Confirm public sharing and destructive schema changes.
5. Verify just the changed items or aggregate; return the page link. Distinguish
   saved data from visually verified output.

Load only what the task needs: [reads and edits](reference/operations.md),
[composition](reference/composition.md), [blocks](reference/blocks.md),
[tables](reference/tables-and-views.md), [dashboards](reference/dashboards.md),
[Canvas, SVG and slides](reference/visuals.md), [recipes](recipes/workflows.md),
[tool catalog](reference/tools.md).
