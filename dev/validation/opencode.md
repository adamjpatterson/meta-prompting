# OpenCode validation notes

The detailed one-prompt observations below predate the package split. A later general usage report is recorded separately; it does not establish specific coverage of the separate package or caller-owned continuation.

## Experimental OpenCode reference

The earlier combined-package experiment added client routing and an OpenCode reference based on a user-supplied report from OpenCode 1.19.6. That report describes synchronous `opencode run -s` execution and exported user/assistant messages in the same session. These observations were not independently reproduced here. The earlier OpenCode-to-Codex injection does not count as OpenCode self-delivery.

The revised reference was subsequently exercised by the one-prompt check below. Exact scheduler ordering and multi-prompt continuation remain unverified.

## Live OpenCode one-prompt check — November 21, 2026

- Environment: OpenCode 1.19.6, Linux, Bash, active session `ses_e0112ce32ffexoNnXd3MHjUoDF` ("Testing meta-prompting skill"), identified via `opencode session list` and corroborated by `opencode export` matching this conversation.
- One prompt with an explicit allowance of 1 was submitted with `opencode run -s`. The call blocked and returned the response synchronously.
- `opencode export` afterward showed the prompt exactly once as `user` and the reply exactly once as `assistant` in the same session. No further prompt was sent.
- This confirms the synchronous one-prompt flow: session identification, submission, arrival, response, exactly-once export check, and stopping at the allowance. Multi-prompt continuation on OpenCode remains unverified.

## Limits

The one-prompt result was reported from OpenCode; it was not independently reproduced by the Codex maintainer. Multi-prompt continuation and exact scheduler ordering remain unverified.

## User-reported general use — December 4, 2026

The maintainer reports that the skill appears to generally work well across all supported agents, including this client, and will continue testing as time permits. This is user-reported evidence, not an independently reproduced check. Client versions, installed package revisions, scenarios, prompt counts, and edge-case coverage were not supplied; the report does not establish that every behavior listed as untested above has been exercised.

## CLI compatibility inspection — December 4, 2026

Read-only help inspection in this checkout found OpenCode 2.4.3 exposing `opencode session export [<session>]`; `opencode export --help` displayed top-level help rather than export help. `opencode run --help` still exposed `-s` for selecting a session. The current skill now checks version and help before selecting v1 or v2 export syntax. No prompt was submitted and no live continuation or recovery behavior was tested during this inspection. Historical 1.19.6 observations above retain their original commands.
