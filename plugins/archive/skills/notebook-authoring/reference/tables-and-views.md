# Tables, views and records

Choose one record per entity or event. Use a stable external identifier for
repeat imports. Look up the existing row before creating a duplicate. For a
trend, store one observation per timestamp; today's state cannot reconstruct
yesterday's history.

## Create the table, then define its schema

`workspace_create_page` example (add `parentId` inside a notebook):

```json
{"spaceId":"<space>","preset":"table","title":"Work items","definition":{"defaultViewId":"open","views":[
  {"id":"open","name":"Open","layout":"table","fields":["stage","due","done"],"filters":[{"field":"done","op":"is_not","value":"true"}],"sorts":[{"field":"due","direction":"asc"}]},
  {"id":"stages","name":"By stage","layout":"chart","chartKind":"bar","group":"stage","aggregate":"count"}
]}}
```

`workspace_update_table_schema` for that **new** table:

```json
{"spaceId":"<space>","tableId":"<table>","fields":{"stage":"status","due":"date","done":"checkbox","labels":"tag"},"presentation":{"order":["stage","due","done","labels"],"options":{"stage":["Ready","Blocked","Done"]}}}
```

For an existing table, inspect `workspace_read_table` with `pageId` and
`select:"schema"` before inserting. A schema **replacement** needs a full read:
preserve the complete field map, presentation and relation targets. Never remove
or retype fields just to change their display. Either operation clears values.

## Batch record creation

Use one `workspace_create_page` call per table for up to 200 **supplied** rows:

```json
{"spaceId":"<space>","preset":"record","parentId":"<table>","records":[
  {"title":"Review","properties":{"stage":"Ready","done":false}},
  {"title":"Schedule","properties":{"stage":"Blocked","labels":["ops"]}}
]}
```

The default reply is `{"created":2}`. Add `returnIds:true` only when linking
or editing the new rows immediately. IDs follow input order; each record starts
at version 1. Split larger inputs by table, 200 rows and 1 MiB per request.
Validation failures reject the whole batch; fix the indicated row (1-based).
After a timeout, check for existing records before resending. For one row with
blocks, use the single `title`, `properties`, `blocks` form instead of `records`.
For edits, read the record version and use `setProperty` or `clearProperty`.

## Types and filters

- `shorttext`, `longtext`, `number` (JSON number), `checkbox` (boolean),
  `date` (YYYY-MM-DD), `datetime` (UTC, exactly `YYYY-MM-DDTHH:MM:SSZ`, no
  fractional seconds; keep the original zone in a separate field if needed), `status` (one option),
  `tag` (string array), `textlist`, `url`, `email`, `phone`, `emoji`, `file`,
  `object` (page ID), `objectlist` (IDs), `map`, `expression` (read-only).
- Separate independent dimensions into named properties. `env` and `cpc`
  are fields; `prod` and `no` are values. Page tags organize pages, not rows.
- Saved filters combine with AND. `is` matches a whole value or array member;
  `contains` matches substrings. Other ops: `is_not`, `gt`, `lt`, `is_empty`,
  `is_not_empty`. Omit a rule for All. `is` with an empty value means missing.
- For personal inspection use viewer filters; never edit cells or overwrite a
  shared view to answer a temporary question. Use `insertView` or `updateView`
  for requested saved views. See [operations](operations.md).
- Web layouts: `table`, `list`, `gallery`, `board` (`group`), `calendar`
  (`dateField`), `chart` (`group`, `chartKind`: bar, line, donut, heatmap;
  `aggregate`: count, sum, avg, min, max; `measure` for non-count). A Doc
  plain `view` block shows up to 50 linked rows. Use `view` with `panel` to
  embed a chart. Always calculate against the full filtered set, not the preview.
