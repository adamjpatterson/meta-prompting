# Run recovery

If the command is unavailable or access is blocked, explain the missing executable, shell access, or host permission. Resolve the blocker through the host's normal configuration or permission process. If the active session cannot be verified, stop and ask the user to identify it; do not substitute another session.

If `opencode run -s` hangs, times out, or leaves submission uncertain, do not resubmit: the input may already have been admitted. Stop and report uncertainty. Inspect available delivery evidence for the verified session using the export command selected from CLI help: `opencode export <session-id>` on v1 or `opencode session export <session-id>` on v2. A missing response does not prove that submission failed.

Reserve one prompt from the allowance before invoking `opencode run`. A confirmed failure before submission does not consume the allowance, so release that reservation. Keep successful or uncertain submissions counted once; a timeout, nonzero exit status, or missing response alone does not establish non-submission. Inspection commands do not consume the allowance. Do not automatically reset the allowance or reopen a stopped inquiry when a delayed response appears.
