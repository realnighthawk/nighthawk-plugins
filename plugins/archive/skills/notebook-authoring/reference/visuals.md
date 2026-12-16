# Visual authoring

Choose by what must remain editable. Relationships → Mermaid. Freehand
annotations → Excalidraw. Movable notes → Canvas. Exact geometry → SVG.
Guided sequence → Deck. Values that must stay current → Dashboard.

## Canvas

Omit coordinates for automatic placement. `{"cards":[{"title":"Intake"},{"title":"Review"}]}`
is enough. Use `size` (small, medium, large, full) or explicit geometry only
when placement matters. Edit one card with `updateCard`.

Use `workspace_create_page` with this shape when positioning manually:

```json
{"spaceId":"<space>","preset":"spatial","mode":"canvas","title":"Service boundaries","definition":{"cards":[
  {"id":"edge","kind":"note","title":"Entry","text":"Requests enter here.","x":24,"y":24,"width":280,"height":160,"color":"sky"},
  {"id":"drawing","kind":"image","title":"Service topology","imageFileId":"<file-page-id>","x":328,"y":24,"width":480,"height":320,"color":"paper"}
]}}
```

- Plan lanes and reading order before writing. Use an 8px grid, nonnegative
  coordinates, width 180–720 and height 120–720. Reserve 16–24px gutters.
  For every pair, check that the right edge of one precedes the left edge of
  the other or the bottom edge precedes the other's top. Avoid tiny labels.
- Colors: `paper`, `sand`, `rose`, `sage`, `sky`, `ink`. Assign a meaning to a
  color and use it consistently. Keep text short. Only `note` and `image`
  are native card kinds. A note may also contain a read-only `panel` using the
  [dashboard contract](dashboards.md); a URL or checkbox in note text stays text.
- Use `imageFileId` for a File **page** ID, or `imageUrl` for a suitable external
  image. Store a card's position, size and stable ID when changing its content.
  `setDefinition` replaces all cards. Verify the full extent and opening view.

## SVG and files

Use a `viewBox` matching the drawing bounds. Keep text readable at display
size, leave room around strokes, and align labels and anchors. Include a
`title` and `desc`. Use simple paths, consistent strokes, explicit fill and
stroke values with good contrast. Package fonts as system fallbacks; avoid
external resources, scripts, event handlers and `foreignObject`. SVG renders
as an image; don't depend on page CSS, JavaScript or clickable inner elements.

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 100">
  <title>Request path</title><desc>Client sends a request to the API.</desc>
  <rect width="400" height="100" fill="white"/>
  <path d="M124 50H272m-10-8 10 8-10 8" stroke="#36597d" stroke-width="2" fill="none"/>
  <g font-family="system-ui,sans-serif" font-size="20" fill="#18202a">
    <text x="32" y="57">Client</text><text x="296" y="57">API</text>
  </g>
</svg>
```

1. Validate XML and render at target size. Encode UTF-8 bytes as standard
   Base64 (no data URL prefix). Create a `file` page, then call
   `workspace_upload_file` with `spaceId`, `pageId`, `name:"topology.svg"`,
   `contentType:"image/svg+xml"`, and `base64`. Upload replaces current bytes.
2. Reference that page as `{"id":"topology","kind":"file","fileId":"<file-page-id>"}`
   in a Doc, or `imageFileId` in a Canvas, Deck or Dashboard. Check access and
   MIME type. Publishing spatial media can expose the image; avoid private data.
3. For live overlays use a Dashboard `map` with pins, not numbers burned into
   the SVG. A drawing alone is a snapshot; label its observation date if relevant.

## Diagrams, sketches and decks

- Use Mermaid `flowchart LR` for short flows and `TD` for narrow layouts.
  Group related nodes, minimize edge crossings, label decisions, and split dense
  flows into overview and detail. See [blocks](blocks.md) for step and link syntax.
- A sketch uses `kind:"excalidraw"`, `text` containing a serialized scene with
  `elements`, not an array at the top level. Use for spatial sketches, not data.
  `equation` takes LaTeX source in `text`. Preserve backslashes in JSON.
- Deck: `preset:"spatial"`, `mode:"deck"`. Omit `layout` for automatic title,
  image, two-column, quote or content layout. Use `updateSlide` for edits.
  Slides and cards can share a definition-level `tableId` or `sourceId` and
  embed a `panel`, e.g. `{"title":"Queue","panel":{"group":"stage"}}`.
  Live panels render in the signed-in web workspace. One conclusion per slide. Start
  with the decision, show evidence, end with the next action. Keep private
  speaker context in `notes`. Layouts: `title`, `section`, `content`,
  `two-column` (`secondary`), `quote` (`attribution`), `image` (`imageFileId`,
  `caption`), `diagram` (Mermaid in `text`). Avoid screenshots of long tables.

```json
{"slides":[
  {"id":"intro","layout":"title","title":"Release review","text":"Decision and next steps"},
  {"id":"flow","layout":"diagram","title":"Readiness gate","text":"flowchart LR\n A[Review] --> B{Ready?}\n B -->|Yes| C[Schedule]\n B -->|No| D[Resolve blockers]"}
]}
```
