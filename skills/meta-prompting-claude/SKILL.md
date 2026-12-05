---
name: meta-prompting-claude
license: MIT
description: In Claude Code, proactively reframe work when attempts repeat without progress, an untested premise drives the approach, complexity grows without clarifying the goal, or the conversation drifts. Construct useful context through self-generated prompts in the active conversation. Also use for explicit meta-prompting or recursive self-prompting requests.
compatibility: Requires Claude Code in an interactive session with CronCreate, CronList, and CronDelete scheduling tools available.
metadata:
  version: "0.3.5"
---

# Meta-prompting for Claude Code

## Setup

Compose whatever context would help the current task; choose each subsequent prompt from the developing conversation.

Briefly state what the inquiry should clarify and choose a finite prompt allowance unless the user supplied one. Track the goal, pending prompt, and count in the conversation; the first prompt counts toward the allowance.

## Delivery

Requires `CronCreate`, `CronList`, and `CronDelete` in an interactive Claude Code session for scheduling, inspection, and cancellation. If a required tool is unavailable or scheduling is disabled, explain what is missing; do not substitute another session, resume this session from a shell, or post to the session's messaging socket.

Call `CronCreate` with your prompt, `recurring` set to `false`, and the cron expression `* * * * *`. A one-shot job fires once at the next minute and then deletes itself, so no clock reading is needed. A job that comes due before the turn ends fires once the session is idle, so no extra margin is needed either:

```text
CronCreate
  prompt: "Your prompt text"
  cron: "* * * * *"
  recurring: false
```

The tool result confirms acceptance and reports the next run time; if that time is not within about a minute, delete the job with `CronDelete`, confirm with `CronList` that it is gone, and stop and report the unexpected time instead of scheduling a replacement. If deletion cannot be confirmed, treat the prompt as pending. Scheduled prompts fire only while the session is idle, at one-minute granularity. After acceptance, update the count and end the turn with a brief handoff that states the scheduled prompt verbatim and the count, because the host may not display scheduled prompts in the conversation (observed in the VS Code extension). Wait for arrival as user input before responding; acceptance is not arrival. Open the response with a one-line arrival note naming the prompt number, answer as appropriate, then decide whether another prompt would help.

Keep one prompt pending at a time and count each accepted prompt once. Respect newer user directions: if the user stops or redirects the inquiry while a prompt is pending, delete it with `CronDelete`, and if a delayed prompt still arrives, acknowledge it without answering it or restarting the inquiry. If the pending prompt, goal, or count is unclear, stop and explain the uncertainty. If submission is uncertain, inspect `CronList` rather than automatically resending. For rejected calls and missing arrivals, see [schedule recovery](references/schedule-recovery.md).

## Completion

Stop when the inquiry has clarified enough, a user-specified stopping condition is met, further prompts would not help, or the allowance is exhausted. Missing information is a reason to stop when further inquiry cannot help without it. After the final allowed prompt has been answered, return to the user's task and apply or report the useful result. Do not automatically reset the allowance.

See [the example](references/example.md) for an illustrative inquiry.
