# Agent-managed development

All content in this directory is managed by agents/LLMs and is intended for agent use, rather than human consumption.

If entering here directly, read the repository’s `AGENTS.md` first. No particular development agent or prior conversation is required.

- [Maintenance](maintenance.md): environment, package checks, repository graph and vendored dependency maintenance, client behavior, and handoff.
- [Versioning and releases](versioning.md): shared versions, bump rules, release checks, tags, and publication.
- [Local validation](check.py): run `dev/.venv/bin/python dev/check.py` after installing the development requirements described in Maintenance.
- [Validation regression tests](tests/test_check.py): temporary fixtures for the local check command; run as described in Maintenance.
- [Client delivery internals](client-delivery.md): delivery mechanisms, permissions, visibility, and inquiry state.
- [Priority experiment plan](experiment-plan.md): draft design for testing user-role prompt priority; deferred, not yet approved.
- [Validation records](validation/): existing observations for each client, preserved separately from installable packages.

The [repository graph catalog](../KNOWLEDGE.ttl) indexes the inquiry, delivery, evidence, and maintenance modules in [.knowledge/](../.knowledge/). Load the relevant modules and their declared dependencies before consulting their source links.
