# Efficient reads and edits

Use a fresh `spaceId`, `pageId` and version. Omit read options only for a
complete object. Check `nextOffset` before assuming a selection is complete;
send it as `offset` for the next page. `limit` is at most 200. Full reads
are unchanged on servers without compact reads; check the tool schema first.

| Need | Tool and options (in addition to IDs) |
|---|---|
| Version for metadata edit | `workspace_read_page` with `{"select":"meta"}` |
| Find IDs and heading labels | `workspace_read_page` with `{"select":"outline"}` |
| Verify one card, slide, panel, view or block | `workspace_read_page` with `{"ids":["i2"],"fields":["title"]}` (omit fields for the full item) |
| A heading and its section or a nested subtree | `workspace_read_page` with `{"section":"summary"}` |
| Schema without rows | `workspace_read_table` or `workspace_read_provider_sources` with `{"select":"schema"}` |
| A few rows | Either data tool with `{"fields":["stage","cost"],"limit":3}` |
| Totals on all matching rows | Either data tool with `{"aggregate":"sum","field":"cost","where":{"stage":"Paid"},"group":"currency"}` |

Use `pageId` for a table and `sourceId` for a provider. `where` uses exact
case-insensitive string matches (including array members), AND across keys.
`viewId` intersects a saved table view. `count` counts rows. `sum`, `avg`,
`min`, `max` require a numeric field and skip missing numbers; null is not 0.
Rows carry ID and title, and local rows also carry the **record** version.
Use this version and record ID for a `setProperty` edit, never the table version.

## Atomic patches

For 1–200 **existing local rows** in one table, read `workspace_read_table`
with `ids` or a bounded filter. Use its table `version` and each record version:

```json
{"spaceId":"<space>","pageId":"<table>","version":2,"ops":[
  {"op":"updateRecord","id":"<a>","version":1,"properties":{"done":true}},
  {"op":"updateRecord","id":"<b>","version":3,"title":"Review","properties":{"owner":null}}
]}
```

Only `updateRecord` ops, one per row. Null clears a field. The response gives
`updated` and the unchanged table version. Verify by ID; re-read all affected
versions on conflict. Never target provider rows.

`workspace_patch_page` uses the current `version` and ordered `ops`. One failure
rejects the entire batch. Keep IDs stable. Example ops:

```json
[
  {"op":"insertPanel","panel":{"id":"held","title":"Held","where":{"stage":"Held"}},"after":"total"},
  {"op":"movePanel","id":"held","before":"total"},
  {"op":"updatePanel","id":"total","title":"All deliveries"}
]
```

Use insert/update/move/delete + Panel, Card, Slide or View. Inserts use the
corresponding lowercase singular key, e.g. `insertSlide` takes `slide`. Inserts
and moves accept one sibling `before` or `after`; omission appends. A move
changes order, not a positioned card's coordinates. Updates name only changed
top-level fields; null removes a layout property. Nested arrays and objects
are replaced as a unit. Read the item before changing its filters or panel.

Blocks use plain `insert` (`block`), `update`, `move`, `delete`. Insert/move
also accept `parentId`. Moves carry the subtree. Delete cascades unless
`children:"promote"`. `setMeta` is partial. `setProperty` takes `field` and
`value`; `clearProperty` takes `field`.

`setDefinition`, `replaceBlocks`, `setProperties`, `workspace_set_page_tags`
and `workspace_update_table_schema` replace complete values. Read the full
current state first and preserve other keys. Don't mix `setDefinition` and
layout-item edits. Use `workspace_move_page` to preserve history. Archive via
`workspace_set_page_archived`. Use `workspace_read_changes` to track revisions.

## Sharing and limits

Confirm before publishing: anyone with the live link can read it without sign-in.
Revocation cannot recall copies. Republishing after unpublishing changes the URL.
Check spatial images for sensitive content. Private attachments, embedded live
panels and speaker notes are omitted. Dashboards are workspace-only. Respect
permissions; only owners manage members and provider connections.

- Up to 200 ops and 1 MiB of request JSON per create/patch. Split long documents.
- 8 MiB per decoded file. Upload replaces the current bytes.
- Diagram or equation: 10,000 bytes. Excalidraw: 64 KiB and 1,000 elements.
