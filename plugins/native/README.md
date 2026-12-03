# Native harness skills

The native agent harness uses the same skill files as the client plugins: every skill under `plugins/*/skills` whose
frontmatter carries the harness fields (`preload:`, `tools:` or `always:`) is a harness skill. This directory holds the
harness side's build and contract: the Dockerfile that gathers those files into `ghcr.io/realnighthawk/harness-skills`
(pinned by the agent-harness tenant chart's `skills.image`), the lint and the tests.

There is no second edition. A skill edit lands once, in its plugin directory, and the client plugins and the native
image read the same `SKILL.md`. The harness-only skills live beside the others:
`plugins/goals/skills/life-engine`, `plugins/mission-control/skills/signed-in-browser` and
`plugins/mission-control/skills/linkedin-messaging`.

```
plugins/native/
  Dockerfile      gathers plugins/*/skills into the image (the build context is the repository root)
  tools/lint.py   the harness contract: frontmatter, preload/tools, size, secret and script checks, on harness skills
  tests/          the skill contract tests and their JSON contracts
  Makefile        `make check` runs the lint and the tests
```

CI runs `make -C plugins/native check` before the image is published. The agent-harness chart pins a published `sha-…`
tag.
