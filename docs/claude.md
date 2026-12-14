# Meta-prompting for Claude Code

This package uses Claude Code's built-in `CronCreate` tool to schedule a prompt for the current session, end the current turn, and continue after arrival in the same conversation.

## Installation

Choose user-account or project-local installation to avoid duplicate entries.

### User-account installation

Enter this in Claude Code for use across projects:

```text
Install the meta-prompting-claude skill from https://github.com/adamjpatterson/meta-prompting, branch main, path skills/meta-prompting-claude, into ~/.claude/skills/meta-prompting-claude/. Copy the complete skill folder, including its license and references. Preserve any existing local edits and confirm the installed path.
```

### Project-local installation

Open Claude Code in the destination project and enter:

```text
Install the meta-prompting-claude skill from https://github.com/adamjpatterson/meta-prompting, branch main, path skills/meta-prompting-claude, into this project's .claude/skills directory as meta-prompting-claude/. Copy the complete skill folder, including its license and references. Preserve any existing local edits and confirm the installed path.
```

### After installation

Type `/` and look for `meta-prompting-claude` in the menu without submitting it. This checks discovery. See [Usage](#usage) to start an inquiry. Run `/reload-skills` if the skill does not appear, then reload the VS Code window or restart the session if needed.

### Updating

Ask Claude Code:

```text
Update my installed meta-prompting-claude skill from https://github.com/adamjpatterson/meta-prompting, branch main, path skills/meta-prompting-claude. Keep its current installation location and preserve any local edits. Reread the updated SKILL.md when finished.
```

## Usage

The skill instructs the assistant to use it autonomously when work repeats without progress, relies on an untested premise, accumulates complexity, or drifts from the goal. It can reconsider the approach while preserving your objective.

You can also request it directly:

> Use /meta-prompting-claude to develop an approach to [your problem]. Allow up to four prompts and stop when there is a concrete next action.

### Anatomy of the prompt

The request has four parts:

| Part              | Example                                     | Purpose                                                                    |
| ----------------- | ------------------------------------------- | -------------------------------------------------------------------------- |
| Skill instruction | `Use /meta-prompting-claude`                | Selects the skill                                                          |
| Problem statement | `develop an approach to [your problem]`     | Gives the inquiry a goal; replace the placeholder with your actual problem |
| Prompt allowance  | `Allow up to four prompts`                  | Sets the maximum number of self-generated prompts, including the first     |
| Stop condition    | `stop when there is a concrete next action` | Describes when the inquiry has accomplished enough                         |

The allowance is a ceiling; the skill instructs the assistant to stop earlier if the condition is met. You can omit both the allowance and the stop condition. If the allowance is omitted, the skill chooses one; if the stop condition is omitted, it judges when the inquiry has clarified enough. Each scheduled prompt starts a subsequent conversation turn.

### A first task

For a concrete first task, open a project with a README and enter this in Claude Code:

> Use /meta-prompting-claude to review this project's README from a first-time user's perspective. Allow up to three prompts. Stop when you have identified the most important onboarding improvement and explained why it matters. Present your recommendation before editing.

## What to expect

The assistant schedules each self-generated prompt for the next minute, then responds when it arrives. Delivery waits until the current turn finishes, so there may be a short pause between responses.

In the VS Code extension, scheduled prompts may be hidden. The assistant repeats the prompt before waiting and identifies its arrival when responding. It uses each response to decide whether another prompt would help, up to the allowance. You can stop or redirect the inquiry at any time; the assistant cancels any pending prompt.

## Requirements

Use an interactive Claude Code session with scheduling enabled and `CronCreate`, `CronList`, and `CronDelete` available. The skill uses your existing session and needs no separate model or API key.

## Troubleshooting

### Skill is missing from the selector

Run `/reload-skills`. If it still does not appear, reload the VS Code window or restart the session.

Avoid duplicate personal and project-local copies.

### Scheduling is rejected

Ask the assistant to identify the blocker. Check the host's permissions and whether scheduling has been disabled with `CLAUDE_CODE_DISABLE_CRON`.

### Prompt does not arrive

In the VS Code extension, look for the assistant's arrival note rather than a separate prompt message. Delivery waits while the assistant is working or waiting on another tool. Scheduled prompts belong to the running session and stop firing when Claude Code exits; a pending prompt whose time has passed is not restored on resume. If the session was closed or resumed, ask the assistant to check pending jobs before trying again.
