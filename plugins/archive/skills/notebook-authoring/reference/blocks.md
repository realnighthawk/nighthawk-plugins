# Block reference

Blocks are a flat array on a page. Nesting comes from `parentId`, up to eight
levels deep. Edit them with `workspace_patch_page`: ops name individual
blocks, and anything they do not name is left alone.

## Fields

Every block carries `id` and `kind`. The rest apply per kind.

| Field | Applies to | Meaning |
|---|---|---|
| `id` | all | Stable identifier. Keep it across edits so history stays meaningful. |
| `kind` | all | One of the kinds below. |
| `text` | text-bearing kinds | The content. For `diagram`, this is Mermaid source. For `equation`, LaTeX. |
| `parentId` | all | Parent block's `id`. Omit for a top-level block. |
| `bold`, `italic` | text-bearing kinds | Whole-block emphasis. |
| `marks` | text-bearing kinds | Inline ranges — partial bold, links, colour, mentions. |
| `checked` | `checkbox` | Done state. |
| `language` | `code` | Syntax highlighting hint, e.g. `go`, `ts`. |
| `attachmentId` | `file` | An uploaded attachment. |
| `fileId` | `file` | A File page's file. |
| `pageId` | `pagelink` | Target page. Survives moves and renames, and appears in the target's backlinks. |
| `tableId`, `viewId` | `view` | Required table page ID and optional saved view ID. Never send `definitionId`. |
| `panel` | `view` | Instead of top-level table/view IDs, embed a read-only [panel](dashboards.md), e.g. `{"kind":"view","id":"stage","panel":{"tableId":"<id>","group":"stage"}}`. |
| `table` | `table` | Inline table cell data. |
| `columnWidth` | `column` | Relative width; siblings adjust proportionally. |
| `width` | media kinds | Display width. |

## Kinds

**Text** — `paragraph`, `heading`, `heading2`, `heading3`, `quote`, `callout`,
`code`

**Lists** — `bullet`, `numbered`, `checkbox`

**Structure** — `divider`, `toggle`, `row`, `column`, `table-of-contents`

A `row` holds `column` children; each column holds its own blocks. Columns wrap
on narrow screens.

**References** — `pagelink` (internal, preferred over pasting a URL),
`bookmark` (external URL)

**Data** — `table` (inline cells), `view` (linked records from a table; renders as
a placeholder on published pages, because live data needs workspace access)

**Media and embeds** — `file`, `video-embed` (YouTube, Vimeo), `audio-embed`
(Spotify, SoundCloud), `web-embed` (Figma, CodePen, Miro, maps)

Embeds contact their provider when loaded, and the provider can refuse to
embed an otherwise valid URL. Publishing an embed shares its link with anyone
who can open the page.

**Rendered source** — `diagram` (Mermaid), `equation` (LaTeX, rendered with
KaTeX), `excalidraw` (freehand scene)

Source for `diagram` and `equation` is capped at 10,000 bytes; an Excalidraw
scene at 64 KiB and 1,000 elements. All three render in a sandboxed frame with
links and external images disabled.

## Diagram syntax

`diagram` blocks hold Mermaid in `text`, with Archive-specific additions:

```
%% step: idA, subgraphB          reveal progressively
e1@{ animate: true }             animate one edge
click A "/pages/<pageId>"        link a node to a page
NodeA:::accent                   colour a node
```

Colours: `accent`, `sand`, `sage`, `sky`, `rose`, `muted`, `ghost`. Shapes
already self-colour — databases sage, decisions sand, circles accent — so add
colour only to carry meaning, and reserve `accent` for the single most
important node.

A deck slide with layout `diagram` also holds Mermaid source in `text`.

## Unknown kinds

The contract is versioned and additive. If a page holds a `kind` you do not
recognise, **pass it through untouched**. Every renderer is required to ignore
unknown kinds without dropping them, and a round-trip that discards them
destroys content silently.
