# Composing a useful workspace

1. Name the audience, recurring decision and next action. For “track the rollout,”
   ask what counts as complete if the data doesn't say. Find the real source,
   owner, units, time zone and refresh expectations. Reuse existing IDs.
2. Choose one entry point. Reading an explanation → Doc. Browsing a set of
   related artifacts → Notebook. Updating repeated items → Table. Scanning
   several signals and acting → Dashboard. Exploring a spatial arrangement →
   Canvas. Walking someone through a story → Deck. Exact artwork → File.
3. Start with the smallest connected structure. A task list rarely needs a
   notebook, dashboard *and* deck. Add a surface only for a distinct job.
   Create dependencies first: notebook, tables/schema, records, views, then
   dashboards and narrative pages. Reuse an existing notebook when appropriate.
4. Keep the most important answer or action visible first. Use short, specific
   titles and place units in labels. Reserve headings for real sections. Put
   background after the decision. Link to details instead of repeating them.

## Document composition

For peers use one row and two or three columns. For sequences use a vertical
list. Never use blank paragraphs to simulate spacing. Keep a subtree contiguous
in depth-first order. This example pairs an explanation with a linked view;
substitute real IDs, and confirm `viewId` belongs to that table.

```json
[
  {"kind":"row","id":"review"},
  {"kind":"column","id":"context","parentId":"review","columnWidth":1},
  {"kind":"paragraph","id":"instructions","parentId":"context","text":"Review blocked items before the next window."},
  {"kind":"column","id":"queue","parentId":"review","columnWidth":2},
  {"kind":"view","id":"exceptions","parentId":"queue","tableId":"<table-page-id>","viewId":"blocked"}
]
```

Keep each column meaningful when stacked. Put wide tables on their own row.
Use an inline table for small static comparisons, not operational records.
Use a pagelink for the source or next step. A table cell is plain text.

## Quality gate

- Read the saved version. Compare title, parent, child order, IDs and preserved
  fields against the pre-edit read. On conflict, reconcile against the new read.
- Open referenced tables, records, views and files with the audience's access
  in mind. Templates can retain bindings to the original table; check them.
- Validate totals against raw records. Exercise an empty result, missing value,
  combined filters and reset. Don't mutate a real record as a demonstration.
- If a browser is available, inspect a laptop and narrow phone: labels fit,
  charts have text equivalents, essential controls are keyboard reachable,
  and the whole page doesn't scroll sideways. Verify public rendering separately
  only when publishing was requested and approved.
