# Maintenance

Run the commands below from the repository root. Inspect the working tree and preserve user and other-agent changes before editing. Keep durable maintenance guidance here so another agent can continue without conversation history.

## Environment

Use Python 3.11+ and Git for the pinned validator installation. Use the user's selected Python interpreter when specified; otherwise select a compatible installed interpreter. Create the Git-ignored environment with that interpreter (`python` below is an example command name):

```bash
python -m venv dev/.venv
dev/.venv/bin/python -m pip install -r dev/requirements.txt
```

Invoke the environment directly; activation is unnecessary. On Windows, substitute `dev/.venv/Scripts/python.exe` for Python and `dev/.venv/Scripts/skills-ref.exe` for the validator. Do not install development requirements into the user's active environment or copy the environment between machines.

To refresh an existing environment while retaining the pinned validator revision, run `dev/.venv/bin/python -m pip install --upgrade -r dev/requirements.txt`, then `dev/.venv/bin/python -m pip check`.

The requirements file pins the [Agent Skills reference validator](https://github.com/agentskills/agentskills/tree/main/skills-ref) to an upstream commit. It also includes the vendored graph skill’s RDFLib requirement. These development dependencies are not part of meta-prompting skill installation.

## Package sources

| Content | Authoritative location |
| --- | --- |
| Client-specific operating instructions | `skills/meta-prompting-{codex,opencode,claude}/SKILL.md` |
| Package examples and recovery instructions | Each package's `references/` |
| Codex display and invocation metadata | `skills/meta-prompting-codex/agents/openai.yaml` |
| User installation, usage, and troubleshooting | `docs/{codex,opencode,claude}.md` |
| Historical development observations | `dev/validation/` |

Keep each package independently installable and specific to its host. Preserve freely composed prompts and bounded inquiries; packages share the repository version. Update the corresponding user guide when behavior changes.

Follow [Versioning and releases](versioning.md) when deciding whether a change requires a package version bump or preparing a release. Repository-only maintenance does not require a release.

Project-local `.agents/skills/meta-prompting-codex` and `.claude/skills/meta-prompting-claude` may link to their source packages for discovery during development. Check the actual local setup rather than assuming those links exist in a fresh checkout. These paths identify host-specific packages, not which agent may maintain them.

## Repository graph maintenance

The project-local `.agents/skills/semantic-knowledge-graph-codex/` is a vendored development dependency for creating, revising, validating, and visualizing the repository graph. [`KNOWLEDGE.ttl`](../KNOWLEDGE.ttl) is the catalog; the connected modules live in [`.knowledge/`](../.knowledge/). Read the catalog first, then select relevant modules and load their declared dependencies before following source links. Shared concepts use the `urn:meta-prompting:` namespace. Other agents can read the vendored skill's `SKILL.md` directly. It is not included in the installable meta-prompting packages and does not share their version.

Upstream: `adamjpatterson/semantic-knowledge-graph`, package `skills/semantic-knowledge-graph-codex`. Preserve its MIT license and keep the vendored implementation unmodified; propose fixes upstream rather than creating a local fork.

For an update, obtain the complete package from upstream in a temporary location and review its differences before replacing the tracked copy. Remove obsolete package files as part of replacement, then refresh development dependencies and validate the package and graph. Updating this dependency does not change the meta-prompting package versions.

After changing the repository graph, validate the catalog and every module separately, then check that catalog file links and module source links resolve relative to their containing files:

```bash
for graph_path in KNOWLEDGE.ttl .knowledge/*.ttl; do
  dev/.venv/bin/python .agents/skills/semantic-knowledge-graph-codex/scripts/validate_graph.py "$graph_path" || exit
done
```

The validator does not load module dependencies automatically. The optional `--namespace urn:meta-prompting:` check can validate catalog definitions, but individual modules may reference concepts or vocabulary defined in their declared dependencies; check those definitions across the combined modules.

Graph descriptions link to sources rather than embedding their contents. Review them against current files; structural validation does not establish factual accuracy. Request visualization separately from construction, following the vendored skill’s references.

Use the graph as a source map: use descriptive labels and explicit relationships to carry meaning, and link to authoritative files for procedures and details. Add comments only for conditions, exceptions, or distinctions not already expressed, such as unverified hypotheses or reported evidence. Apply this convention to the catalog and all modules; do not duplicate commands, release steps, test histories, or implementation details in comments.

## Static verification

After setting up or refreshing `dev/.venv`, run all static checks with one command from the repository root:

```bash
dev/.venv/bin/python dev/check.py
```

The [check script](check.py) validates all four skill packages, graph structure and local targets, catalog coverage and module definition dependencies, Markdown links, package link containment, the three meta-prompting package licenses, and staged and unstaged whitespace. Catalog entries must identify unique Turtle files in `.knowledge/`, cover every module, and supply definitions through their declared dependencies. Both required and optional module relationships must reference catalog entries; optional relationships do not supply definitions. It exits nonzero if a check fails. Markdown links and images are parsed, including reference links; remote URLs are skipped, and heading fragments are not validated. Package `file:` URLs and absolute filesystem paths are rejected because installed copies must be portable; repository documentation's local file URLs and absolute paths are checked for existence. Package licenses must match the repository license. Checks read the current working tree, including new Markdown files; they do not certify a separate committed revision. No hooks or background services are required. These checks do not exercise live client behavior.

Run validation regression tests after changing the check script:

```bash
dev/.venv/bin/python -m unittest discover -s dev/tests -v
```

The tests use temporary repositories and fixtures to check successful validation and failure detection. They run separately from `dev/check.py`.

The individual package commands remain available for targeted checks of the three meta-prompting packages and the vendored development skill:

```bash
dev/.venv/bin/skills-ref validate skills/meta-prompting-codex
dev/.venv/bin/skills-ref validate skills/meta-prompting-opencode
dev/.venv/bin/skills-ref validate skills/meta-prompting-claude
dev/.venv/bin/skills-ref validate .agents/skills/semantic-knowledge-graph-codex
```

Check local Markdown links across the root README, client guides, development records, and package references. Resolve relative links from each Markdown file’s directory and ensure package links stay inside that package; installed copies must not depend on files elsewhere in this repository. Preserve paragraph formatting and run `git diff --check`.

The reference validator checks metadata, not message delivery or behavior. Report each check actually performed and any failures or unavailable checks.

## Client behavior and live checks

[Client delivery internals](client-delivery.md) collects the mechanism, permission, visibility, and state explanations kept out of user guides.

| Host | Delivery and continuation | Record |
| --- | --- | --- |
| Codex | Queue to the active thread, end the turn, observe arrival, then choose whether to continue | [Codex](validation/codex.md) |
| OpenCode | Submit synchronously to the verified active session; the calling agent chooses any follow-up after the response returns | [OpenCode](validation/opencode.md) |
| Claude Code | Schedule a one-shot task in the active session, end the turn, observe arrival, then choose whether to continue | [Claude Code](validation/claude.md) |

When exercising a skill, first read its current `SKILL.md`. Track the test goal, pending prompt, and finite allowance in the conversation. Keep one prompt pending at a time and distinguish submission acceptance from observed arrival. These are live-test mechanics, not instructions to initiate an inquiry during routine maintenance.

Delivery changes must preserve the [delivery requirement](client-delivery.md#delivery-requirement): assistant-written text arriving as a user-role message in the active conversation. For delivery changes, use a bounded live check in the affected client when needed. Do not invoke a separate model or another client's workflow as a substitute. If the required client is unavailable, report that limitation rather than claiming live validation.

Before a live check, confirm `codex queue --help` or `opencode run --help` in the affected client’s shell, or confirm that Claude Code exposes `CronCreate`. Start with a one-prompt delivery check. When testing adaptation, choose the next prompt from the previous response. Verify stopping at the goal or allowance and inspect delivery evidence for duplicate submissions. For interruption tests, use an actual user stop or redirection rather than assistant-authored imitation.

Record environment, observations, and untested behavior in the appropriate validation file. Preserve historical results and distinguish user-reported observations from independently reproduced behavior. Documentation moves alone do not require sending prompts or scheduling jobs.

## Commit and handoff

Follow user instructions for committing and pushing and the attribution rules in root `AGENTS.md`. Keep unrelated changes intact. Report the change, verification performed, remaining work, and commit/push status. Keep transient progress in the handoff; validation records are for observations, not routine status reports.
