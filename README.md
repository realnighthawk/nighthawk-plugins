<img src="assets/mission-control.svg" width="96" align="right" alt="Mission Control">

# Mission Control plugins

Public client plugins for the Agent Harness and its memory (each workspace runs [Hindsight](https://github.com/vectorize-io/hindsight)).

| Client | Path | Sign-in |
|--------|------|---------|
| Claude Code | [plugins/mission-control/](plugins/mission-control/README.md) | OAuth, `claude plugin install mission-control@mission-control-plugins --scope user` |
| oh-my-pi | [plugins/mission-control/](plugins/mission-control/README.md) | One OAuth sign-in for the public MCP; managed sandboxes use a pinned private setup |
| Claude app | [plugins/claude-app/](plugins/claude-app/README.md) | OAuth (memory only) |
| ChatGPT | [plugins/chatgpt-memory/](plugins/chatgpt-memory/README.md) | OAuth (memory only) |

Every client gets Hippocampus (memory). Mission Control adds one connection, to the platform's connections (finance, maps, life, retro,
health, FPL, Reddit, the workstation browser and whatever the person connects in the web app). The plugin names no service: connections are made
and signed in on the Connections page, and their tools appear in the agent. The browser is omp's built-in one, attached to the person's
workstation. A managed sandbox reaches the same connections directly. The hosted apps are memory-only.

## Install

```bash
npx @nighthawklabs/mission-control   # mc + the plugin in Claude Code and/or oh-my-pi, then sign-in
mc claude                            # or: mc omp
```

## Skills

The plugins ship portable Agent Skills, written to the Claude Agent Skills format. `plugins/*/skills`
is the source.

| Skill | What it does |
|---|---|
| `fpl-gameweek-planner` | Plans a Fantasy Premier League gameweek: squad, transfers, XI, captain, chips, league overlay |
| `manage-goals` | Creates and changes goals and tasks in the Life engine |
| `manage-calendar` | Puts the person's events, reminders and routines in whatever calendar is connected; nothing is created when none is |
| `travel-planner` | Plans a trip in TREK with maps research, itinerary checks, budget and packing |
| `view-builder` | Builds, revises, opens or removes Life Engine artifacts: documents, decks, live app-backed screens, and trackers or lists backed by an app |
| `workspace` | Where projects live (`/workspace`), what persists, what the sandbox can reach, and how to report back |
| `skill-authoring` | Authors, reviews and releases Agent Skills in a repository |
| `notebook-authoring` | Authors pages, tables, decks, canvases and links in an Archive workspace |

### Any agent — skills only

```bash
npx skills add realnighthawk/nighthawk-plugins        # pick skills and harnesses interactively; -g for user scope
npx skills update
```

[`vercel-labs/skills`](https://github.com/vercel-labs/skills) installs into Cursor, Codex, opencode, Gemini and the
rest. It does not configure MCP servers. The Claude Code and oh-my-pi plugins register the connection from
`plugins/mission-control/.mcp.json`; for any other agent add it to its MCP config, and it signs in by OAuth on first use:

```json
{ "mcpServers": { "shared": { "type": "http", "url": "https://api.nighthawklabs.org/mcp" } } }
```

Strict YAML parsers skip a skill whose `description:` contains `: ` or ` #`; `make -C plugins/native check` fails on it.

### Native harness skills

The native agent harness (the tenant worker) reads the same skill files as the client plugins. A skill under
`plugins/*/skills` with a harness field in its frontmatter (`preload:`, `tools:` or `always:`) is installed into the
image `ghcr.io/realnighthawk/harness-skills`, pinned by the agent-harness tenant chart's `skills.image`. There is no
second edition: a procedure change lands once, and `make -C plugins/native check` is the harness side's contract.
The harness-only skills live beside the others: `plugins/goals/skills/life-engine`,
`plugins/browser/skills/signed-in-browser` and `plugins/browser/skills/linkedin-messaging`.

`plugins/native/` holds the image Dockerfile, the lint and the tests, not a copy of the skills.

## Repository layout

```
plugins/mission-control/  Mission Control manifests, shared and direct MCP configs, skills, hooks, commands, agents
plugins/{services,workspace,goals,travel,fpl,browser,archive}/  domain skill plugins (services and workspace are on every agent)
plugins/<client>/         the memory-only client plugins
plugins/native/           the native image build and its skill contract (the ghcr.io/realnighthawk/harness-skills image)
packages/mission-control/ npm installer: `npx @nighthawklabs/mission-control` sets up mc and the plugin in Claude Code and oh-my-pi
shared/                   the memory protocol, rendered into each client
scripts/sync-shared.py    regenerate the client memory text and verify identity/endpoints
```

## Generated files

The memory protocol is written once in `shared/` and rendered into each client's rule, `AGENTS.md` or skill. CI fails
when a generated tree is stale:

```bash
python3 scripts/sync-shared.py           # regenerate the memory text
python3 scripts/sync-shared.py --check
```

## Tests

```bash
make check
```

That runs the sync check, the Mission Control hook test and the installer package test.

## Related

- Memory: the workspace's Hindsight, reached through the router at `/memory/mcp/<agent>` (MCP) and `/memory/v1/` (REST).
- Memory Explorer UI: `agent-web`.
