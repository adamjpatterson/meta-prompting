# Session startup

At the start of each new session, read the `KNOWLEDGE.ttl` catalog before substantive repository work. Then read the modules in `.knowledge/` relevant to the task, along with their declared dependencies. Use their source links to consult relevant files and verify details against the current repository.

# Project layout

This repository develops client-specific meta-prompting skills.

- `README.md`: shared introduction and links to client guides.
- `KNOWLEDGE.ttl`: catalog of the source-linked repository graph, read at session startup.
- `.knowledge/`: repository graph modules described by the catalog.
- `docs/codex.md`, `docs/opencode.md`, and `docs/claude.md`: client installation and usage guides.
- `dev/`: agent-managed maintenance instructions, isolated development dependencies, and client validation records.
- `skills/meta-prompting-codex/`, `skills/meta-prompting-opencode/`, and `skills/meta-prompting-claude/`: independently installable instructions, licenses, and references.
- `skills/meta-prompting-codex/agents/openai.yaml`: Codex display and invocation metadata.
- `.agents/skills/meta-prompting-codex`: relative symlink for project-local Codex discovery.
- `.agents/skills/semantic-knowledge-graph-codex/`: vendored upstream skill for maintaining this repository’s graph, separate from the meta-prompting packages.
- `.claude/skills/meta-prompting-claude`: relative symlink for project-local Claude Code discovery.

# Development

Read `dev/README.md` and `dev/maintenance.md` before maintaining the project. This guidance applies to any development agent, independent of client or prior conversation. Keep maintenance details in `dev/` and user documentation focused on installing and using the skills. Install development dependencies in the ignored `dev/.venv`, not the user's active environment.

Keep prose paragraphs unwrapped; preserve line breaks needed by code, tables, and lists. Preserve existing research records unless the user requests their removal.

# Commit attribution

Keep the user's configured Git author. Every agent that contributes substantively to a change should add its own `Co-authored-by: Name <email>` trailer when creating the commit, using its established attribution identity. Credit substantive collaborators, whether human or agent, and preserve existing co-author trailers. Merely reviewing, testing, or committing someone else's changes does not by itself establish co-authorship.

For Codex, use `Codex <noreply@openai.com>`; for Claude Code, use `Claude <noreply@anthropic.com>`, including the model name when known. Other agents should use their documented attribution identity rather than inventing an email address.
