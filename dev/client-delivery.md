# Client delivery internals

Agent-managed reference for delivery mechanics moved out of the user guides. The installable packages remain authoritative for operating instructions; validation observations remain in [validation/](validation/).

## Delivery requirement

The experiment tests the README's priority hypothesis: self-generated prompts delivered under the user role rather than the assistant role. Every delivery mechanism must therefore (1) carry text written by the assistant and (2) place it in the active conversation as a user-role message whose content is that text, as far as can be established. Treat any change that wraps the text, adds framing the host presents to the model, or moves delivery to another role or session as breaking the experiment, even when it improves convenience. Verify a mechanism by the stored message role and content and by the assistant's account of its input, and say which evidence was used.

Keep provenance intact: do not make self-generated turns indistinguishable from typed user input in host records or bypass host scheduling to do so. Actual user directions still take precedence over a pending prompt. Questions about measured effects belong to test planning, not to the delivery mechanism.

## Shared allowance rule

Confirmed failures before submission do not consume the allowance; uncertain submissions remain counted and must not be resent automatically. Codex and Claude update counts after acceptance. OpenCode reserves a prompt before its synchronous call and releases that reservation only when non-submission is confirmed.

## Codex

```mermaid
flowchart TD
    A[Establish goal and prompt allowance] --> B[Assistant composes a prompt]
    B --> C[Call codex queue for the current thread]
    C --> D[End turn and wait for delivery]
    D --> E[Address prompt using accumulated context]
    E --> F{Continue?}
    F -->|Yes| B
    F -->|No| G[Deliver the result and return to the task]
    classDef default fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e;
```

Codex supplies model execution and message delivery. The skill guides the assistant in choosing prompts and using their responses to clarify the task, reconsider assumptions, or bring a wandering conversation back to its goal. The inquiry continues only while another prompt would help, the goal remains unmet, and the prompt allowance has not been exhausted.

### Prompt delivery

The assistant operates the queue; you do not need to paste its prompts. For example, it can submit a prompt using Bash:

```bash
codex queue --thread "${CODEX_THREAD_ID:?Current thread is unavailable}" \
  --message 'What observation would let the user recognize success?'
```

The assistant then ends its turn. A successful command establishes acceptance; the skill specifies that the agent must observe actual arrival in the conversation before continuing.

## Requirements

The host must provide a shell tool, `codex queue`, and `CODEX_THREAD_ID` for the active conversation. The skill uses the existing Codex session; it needs no separate model or API key.

### Execution permissions

The shell launches `codex queue`, which connects to a local Codex app server or starts one as needed. The app server accepts the request to add a message to the conversation.

- **Restricted access:** the sandbox may block filesystem access needed to start or contact the app server. The assistant can request broader access for the command when the host's approval settings permit it.
- **Full access:** commands run without the filesystem sandbox restriction, so that sandbox approval step is unnecessary. Operating-system permissions still apply.

Full access is not required. The requirement is that the command can reach a working app server, either within the sandbox or through approved execution. These settings belong to the host, not the skill. See the [Codex permissions guide](https://learn.chatgpt.com/docs/permission-modes).

## State and stopping

The skill instructs the assistant to keep the goal, prompt allowance, and pending prompt in the conversation. It calls for one pending prompt at a time and stopping when the goal is met or the allowance is exhausted. The assistant tracks the allowance itself.

If sending fails with an uncertain outcome, the skill instructs the assistant to inspect delivery evidence before deciding how to recover, rather than resend automatically: the prompt may already have been accepted. It also instructs the assistant to respect new user directions, including a request to stop while a prompt is pending.


## OpenCode

```mermaid
flowchart TD
    A[Establish goal and prompt allowance] --> B[Assistant composes a prompt]
    B --> C[Submit prompt to the active session]
    C --> D[Receiving execution answers]
    D --> E[Command returns the response to the caller]
    E --> F{Continue?}
    F -->|Yes| B
    F -->|No| G[Deliver the result and return to the task]
    classDef default fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e;
```

OpenCode supplies model execution and message delivery. The assistant that starts the inquiry manages the loop: it uses each returned response to decide whether another prompt would help. The inquiry continues while the goal remains unmet and the prompt allowance has not been exhausted.

### Prompt delivery

The assistant operates the command; you do not need to paste its prompts. It checks the installed version and verifies export help: v1 uses `opencode export <session-id>`, while v2 uses `opencode session export <session-id>`. It verifies the current session using `opencode session list` and matching exported conversation history. A successful help exit alone is insufficient because an unknown command may display top-level help. For example, it can submit a prompt using Bash:

```bash
opencode run -s '<active-session-id>' \
  'What observation would let the user recognize success? Answer without submitting another prompt.'
```

The `-s` argument selects the existing session. The call waits until the response returns. The skill instructs the receiving execution to answer without submitting another prompt, leaving follow-up decisions to the assistant that made the call. That assistant uses the returned response to continue the inquiry or report its result; it does not answer the same prompt a second time.

## Requirements

The host must provide OpenCode, a shell tool, the `opencode` executable, and access to the active session. The assistant verifies the session ID before submission. The skill uses your configured OpenCode installation and an existing conversation.

### Execution permissions

OpenCode's [permission settings](https://opencode.ai/docs/permissions/) govern whether the assistant can load the skill and run shell commands. The command also needs access to the session storage and model configuration used by your OpenCode session. If access is blocked, ask the assistant to identify the missing permission so you can resolve it through your normal host settings.

## State and stopping

The skill instructs the assistant to keep the goal, prompt allowance, and pending prompt in the conversation. It calls for one pending prompt at a time and stopping when the goal is met, another prompt would not help, or the allowance is exhausted. The assistant tracks the allowance itself.

The assistant that starts the inquiry manages subsequent submissions after each command returns. The skill also instructs it to respect newer user directions, including a request to stop, and to leave a stopped inquiry closed when a delayed response arrives.


## Claude Code

```mermaid
flowchart TD
    A[Establish goal and prompt allowance] --> B[Assistant composes a prompt]
    B --> C[Call CronCreate as a one-shot job for the next minute]
    C --> D[End turn and wait for delivery]
    D --> E[Address prompt using accumulated context]
    E --> F{Continue?}
    F -->|Yes| B
    F -->|No| G[Deliver the result and return to the task]
    classDef default fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e;
```

Claude Code supplies model execution and message delivery. The skill guides the assistant in choosing prompts and using their responses to clarify the task, reconsider assumptions, or bring a wandering conversation back to its goal. The inquiry continues only while another prompt would help, the goal remains unmet, and the prompt allowance has not been exhausted.

### Prompt delivery

The assistant operates the scheduler; you do not need to paste its prompts. It calls `CronCreate` with the prompt, the wildcard cron expression `* * * * *`, and `recurring` set to `false`; a one-shot job fires once at the next matching minute and then deletes itself, so no clock reading or pinned date is needed. Claude Code enqueues the prompt when that minute arrives and the session is idle, waiting for the current turn to end if necessary, and the prompt starts a new turn as user input.

The assistant then ends its turn. A successful tool result establishes acceptance and reports the next run time; the skill specifies that the assistant must observe actual arrival in the conversation before continuing.

Delivery is slower than a direct queue: scheduling has one-minute granularity, and jobs fire only between turns. One-shot jobs due at :00 or :30 may fire up to about ninety seconds early.

### Mechanism choice

`CronCreate` is the only Claude Code tool found that enqueues assistant-written text as a user-role turn in the same session. Alternatives considered, based on their tool descriptions: `ScheduleWakeup` works only in `/loop` dynamic mode; `Monitor` streams command output as task notifications rather than delivering a composed prompt; `SendMessage` addresses other agents or sessions and arrives with a peer origin. Resuming the session from a shell, posting to its messaging socket, or automating the editor's input box are excluded because they act outside the active session or disguise provenance.

`CronCreate` accepts only `cron`, `prompt`, `recurring`, and an ineffective `durable`; the client adds `isMeta`, `promptSource`, `turnOrigin`, and related fields when the job fires, and the assistant cannot suppress them. Recheck the stored role and content after client updates, and reconsider the mechanism if a supported tool for same-session user-role delivery appears.

The documentation also states that the scheduler checks for due jobs every second and enqueues them at low priority, so input the user types while a prompt is due is expected to run first; this queue ordering is separate from the message role and has not been observed directly. A job deleted after it has been enqueued may still arrive, which is why the skill stops and reports rather than rescheduling after an unexpected run time.

Open questions before effect testing: capture of the raw API request (would require a logging proxy around a separate interactive session and handling of credentials, so only with user approval); observed ordering when the user types while a scheduled prompt is due; and an actual user stop while a prompt is pending.

### Visibility

Claude Code delivers a scheduled prompt as a user-role message whose content is exactly the assistant-written prompt text, with no wrapper or prefix; this is the user-role delivery the priority hypothesis depends on. The client records bookkeeping fields alongside the message (`isMeta: true`, `promptSource: "system"`, `turnOrigin: "scheduled"`) that are not part of its content, and the VS Code extension does not render meta messages in the chat, so you do not see the prompt. The stored message and the assistant's account of its input agree; the raw API request has not been captured, so recheck after client updates that could forward the metadata or wrap the text. Codex and OpenCode display the self-generated prompt as an ordinary user message. To keep the inquiry readable, the skill instructs the assistant to state each scheduled prompt verbatim in its handoff and to open the next response with an arrival note. Rendering in the terminal interface has not been checked.

## Requirements

The host must provide the `CronCreate`, `CronList`, and `CronDelete` tools in an interactive Claude Code session. The skill uses the existing session; it needs no shell command, clock reading, session identifier, separate model, or API key.

### Execution permissions

`CronCreate` is a built-in tool, so the host's permission mode governs whether the call needs approval. Scheduling can be disabled host-wide with the `CLAUDE_CODE_DISABLE_CRON` environment variable; in that case the skill reports the blocker rather than using another delivery path. Scheduled jobs fire only while Claude Code is running and idle. The official [scheduled tasks documentation](https://code.claude.com/docs/en/scheduled-tasks) says `--resume` and `--continue` restore unexpired jobs except one-shot jobs whose time has passed; the tool description in the December 4, 2026 test session (VS Code extension 2.1.334) instead described jobs as session-only and lost on exit. Either way, a next-minute prompt is normally expired by the time a session is resumed.

## State and stopping

The skill instructs the assistant to keep the goal, prompt allowance, and pending prompt in the conversation. It calls for one pending prompt at a time and stopping when the goal is met, another prompt would not help, or the allowance is exhausted. The assistant tracks the allowance itself.

If a call is rejected before scheduling, the prompt was never submitted and the attempt does not consume the allowance. If a call was accepted but the prompt has not arrived, the skill instructs the assistant to check `CronList` before deciding how to recover, rather than scheduling a duplicate. If the user stops or redirects the inquiry while a prompt is pending, the skill instructs the assistant to delete the job with `CronDelete` and not to answer a delayed arrival.
