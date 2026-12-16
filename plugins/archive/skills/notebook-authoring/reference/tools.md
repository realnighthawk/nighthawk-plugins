# Tool reference

Full catalog of `workspace_*` tools. The `author` profile exposes only the
authoring subset. Use the connected tool list to check availability.

## Orientation

### `workspace_list`

List workspaces this account can access.

### `workspace_list_pages`

List the notebook tree of Docs, Notebooks, Tables, Dashboards, Decks, Canvases, and File
pages. Templates are hidden unless requested.

### `workspace_search`

Search page titles, descriptions, block text, record titles, and record
properties in one workspace.

Required: `query`

### `workspace_read_changes`

Read workspace revision changes since a cursor, starting at zero.

Required: `since`

## Reading pages

### `workspace_read_page`

Prefer `select:"meta"`, `select:"outline"`, `ids` or `section` to a full read.
Use `fields` to project item properties. See [operations](operations.md).

Required: `pageId`

### `workspace_read_page_revisions`

Read the version history and stored blocks of a page.

Required: `pageId`

### `workspace_read_table`

Use `select:"schema"`, a sample (`fields`, `limit`), or an `aggregate` over
`where` and/or `viewId`. Omit options only for the full table.

Required: `pageId`

### `workspace_read_provider_sources`

List available provider IDs and names. Pass `sourceId` to read a normalized
DataSet. Prefer `select:"schema"` without fetching upstream rows, or request
`fields`, `limit` or `aggregate`. External rows are read-only.

## Writing pages

### `workspace_create_page`

Create a page. For multiple records in one table use [batch creation](tables-and-views.md#batch-record-creation).

Required: `preset`

### `workspace_patch_page`

Edit only the relevant blocks, layout items, metadata or record fields.
See [operations](operations.md) for item operations and whole-value replacements.

Required: `pageId`, `version`, `ops`

### `workspace_move_page`

Move a page and its subtree under a new parent, or to the top level.

Required: `pageId`, `version`

### `workspace_set_page_archived`

Archive or restore a page and its subtree.

Required: `pageId`, `version`, `archived`

### `workspace_set_page_tags`

Replace a page's complete tag list.

Required: `pageId`, `tags`

### `workspace_restore_page_revision`

Restore a stored page revision as a new current version.

Required: `pageId`, `version`, `restore`

## Tables

### `workspace_update_table_schema`

Replace a table's field map and optional presentation or relation targets.

Required: `tableId`, `fields`

### `workspace_change_table_field`

Rename, retype, or remove one table field transactionally. Retypes and
removals clear that field's values.

Required: `tableId`, `action`, `field`

## Templates

### `workspace_list_page_templates`

List built-in and workspace page templates. A template is a page archetype
that can be added to any notebook.

### `workspace_create_page_from_template`

Create one page in a notebook from a built-in or workspace page template. The
source template is not modified.

Required: `templateId`, `parentId`

### `workspace_set_page_template`

Mark a doc, table, dashboard, deck, or canvas as a reusable template, or remove the flag.

Required: `pageId`, `version`, `template`

## Files

### `workspace_upload_file`

Upload Base64 bytes to a File page, replacing its current file. Create the
File page first with workspace_create_page if needed.

Required: `pageId`, `name`, `base64`

### `workspace_download_attachment`

Download a page file as a binary MCP resource.

Required: `attachmentId`

### `workspace_preview_attachment`

Return a server-supported page file preview as an image or a typed binary
resource.

Required: `attachmentId`

## Publishing

### `workspace_publish_page`

Create or refresh a live public /p/{slug} link for a Doc, Notebook, Table,
Deck, or Canvas.

Required: `pageId`

### `workspace_unpublish_page`

Revoke a page's live public link.

Required: `pageId`

## Chat and notifications

### `workspace_read_chat`

Read the latest workspace chat page or page backward with the oldest message
ID.

### `workspace_post_chat`

Post a text message in workspace chat as the signed-in account.

Required: `body`

### `workspace_mark_chat_read`

Mark workspace chat read through a message ID from workspace_read_chat.

Required: `through`

### `workspace_list_notifications`

Read the signed-in account's notification inbox.

### `workspace_mark_notifications_read`

Mark notifications read through an ID from workspace_list_notifications.

Required: `through`

## Workspaces and access (owner)

### `workspace_create_space`

Create an empty workspace owned by this account.

Required: `name`

### `workspace_leave_space`

Leave a workspace this account joined. Workspace owners must transfer
ownership first.

### `workspace_list_members`

List workspace members and their roles. Owner access required.

### `workspace_set_member_role`

Grant an existing account workspace access as an editor or viewer, or change
its current role. Owner access required.

Required: `accountId`, `role`

### `workspace_remove_member`

Revoke a member's workspace access. Owner access required.

Required: `accountId`

### `workspace_transfer_ownership`

Transfer workspace ownership to an existing member. The current owner becomes
an editor.

Required: `accountId`

### `workspace_create_invite`

Create a one-use invitation and return its private code. Owner access
required.

Required: `role`

### `workspace_list_invites`

List pending workspace invitations. Owner access required.

### `workspace_revoke_invite`

Revoke an unused invitation. Owner access required.

Required: `id`

### `workspace_accept_invite`

Redeem a one-use invitation as the signed-in account. Returns the workspace ID
and whether approval is pending.

Required: `code`

### `workspace_list_join_requests`

List pending requests to join a workspace. Owner access required.

### `workspace_resolve_join_request`

Approve or decline one pending request. Owner access required.

Required: `accountId`, `approve`

