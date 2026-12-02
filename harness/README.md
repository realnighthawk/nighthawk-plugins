# Harness skills

The native agent harness's skills, built into the image `ghcr.io/realnighthawk/harness-skills` and pinned by the
agent-harness tenant chart's `skills.image`. The tenant worker's init container copies the enabled ones onto the tenant
volume; the model loads a skill when a request matches it.

These are the **harness editions**: each `SKILL.md` carries the harness's frontmatter (`preload:`, `tools:`) and its
procedure uses the harness's meta-tools (`discover_tools`, `load_skills`, `run_code`, `finish_task`). The **portable
editions** for Claude Code, oh-my-pi and the npm package live in `plugins/*/skills` and are staged into the npm tarball
by `packages/cookbook`. A procedure change belongs in both editions; this tree is the one the native loop runs, so do not
let it lag.

```
harness/
  skills/<name>/SKILL.md      the harness edition, with prompts/, scripts/ and references/ beside it
  tools/lint.py               frontmatter, preload/tools, size, secret and script checks
  tests/                      the skill contract tests and their JSON contracts
  Dockerfile                  copies skills/ to /skills in the image
```

`make check` runs the lint and the tests. `.github/workflows/skills-image.yml` builds and publishes the image on a push
that touches this directory; the agent-harness chart pins a published `sha-…` tag.
