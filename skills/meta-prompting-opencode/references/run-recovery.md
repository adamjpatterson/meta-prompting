# Run recovery

If the command is unavailable or access is blocked, explain the missing executable, shell access, or host permission. Resolve the blocker through the host's normal configuration or permission process. If the active session cannot be verified, stop and ask the user to identify it; do not substitute another session.

If `opencode run -s` hangs, times out, or leaves submission uncertain, do not resubmit: the input may already have been admitted. Stop and report uncertainty. Inspect available delivery evidence for the verified session using the export command selected from CLI help: `opencode export <session-id>` on v1 or `opencode session export <session-id>` on v2. A missing response does not prove that submission failed.

Count each `opencode run` call once before invoking it, including a call that later fails or times out. Inspection commands do not consume the allowance. Do not automatically reset the allowance or reopen a stopped inquiry when a delayed response appears.
