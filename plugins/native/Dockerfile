# The native harness's skills image: the same skill files the client plugins ship, gathered from every plugin.
# The build context is the repository root (the workflow sets it); the tenant chart's init container copies the
# enabled skill names onto the tenant-worker. Skills without a SKILL.md (a plugin's manifest-only directories) are skipped.
FROM busybox:1.37
COPY plugins /plugins
RUN mkdir -p /skills \
 && for d in /plugins/*/skills/*; do \
      name="$(basename "$d")"; \
      [ -f "$d/SKILL.md" ] && cp -r "$d" "/skills/$name"; \
    done \
 && rm -rf /plugins
