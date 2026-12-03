# Meta-prompting for Codex

This package uses `codex queue` to deliver a prompt, end the current turn, and continue after arrival in the same conversation.

These instructions target `main` as an installation source.

## Installation

Choose user-account or project-local installation to avoid duplicate entries.

### User-account installation

Open Codex, then enter this in the Codex chat box:

```text
Use $skill-installer to install the meta-prompting-codex skill from adamjpatterson/meta-prompting, path skills/meta-prompting-codex, using --ref main into ~/.agents/skills using --dest.
```

The skill will be installed to `~/.agents/skills/meta-prompting-codex/`, available across your projects.

### Project-local installation

Open Codex in the destination project, then enter this in the Codex chat box:

```text
Use $skill-installer to install the meta-prompting-codex skill from adamjpatterson/meta-prompting, path skills/meta-prompting-codex, using --ref main into this project's .agents/skills directory using --dest.
```

The skill will be installed to `<your-project>/.agents/skills/meta-prompting-codex/`.

The assistant reports the installation location. If the skill does not appear in `/skills`, restart Codex. For an existing copy, see [Updating](#updating).

### Updating

To update, ask Codex:

```text
Update my installed meta-prompting-codex skill from https://github.com/adamjpatterson/meta-prompting, branch main, path skills/meta-prompting-codex. Keep its current installation location and preserve any local edits. Reread the updated SKILL.md when finished.
```

## Usage

The skill instructs the assistant to initiate an inquiry when work repeats without progress, relies on an untested premise, accumulates complexity, or drifts from the goal. It can reconsider the approach while preserving your objective. You can also request it directly:

> Use $meta-prompting-codex to develop an approach to [your problem]. Allow up to four prompts and stop when there is a concrete next action.

### Anatomy of the prompt

The request has four parts:

| Part              | Example                                     | Purpose                                                                    |
| ----------------- | ------------------------------------------- | -------------------------------------------------------------------------- |
| Skill instruction | `Use $meta-prompting-codex`                       | Selects the skill                                                          |
| Problem statement | `develop an approach to [your problem]`     | Gives the inquiry a goal; replace the placeholder with your actual problem |
| Prompt allowance  | `Allow up to four prompts`                  | Sets the maximum number of self-generated prompts, including the first     |
| Stop condition    | `stop when there is a concrete next action` | Describes when the inquiry has accomplished enough                         |

The allowance is a ceiling, not a target. The assistant can stop earlier when the condition is met. You can omit both: the assistant chooses an allowance and judges when the inquiry has clarified enough. Each queued prompt starts a subsequent conversation turn; the allowance counts those prompts, not tool calls.

### A first task

For a concrete first task, open a project with a README and enter this in the Codex chat box:

> Use $meta-prompting-codex to review this project's README from a first-time user's perspective. Allow up to three prompts. Stop when you have identified the most important onboarding improvement and explained why it matters. Present your recommendation before editing.

## What to expect

The assistant sends each self-generated prompt to this conversation, then responds when it arrives. You can see the prompt and response. It uses each response to decide whether another prompt would help, up to the allowance. You can stop or redirect the inquiry at any time.

## Requirements

Codex needs shell access and a working `codex queue` command for the current conversation. The skill uses your existing session and needs no separate model or API key.

## Troubleshooting

### Skill is missing from the selector

Restart Codex if the skill does not appear in `/skills`. Ask which installed copy it is loading and avoid duplicate personal and project copies.

### Prompt cannot be sent

Ask the assistant to identify the blocker. If the host requests permission to send the prompt, review it through the normal approval flow. If delivery is uncertain, ask the assistant to check before trying again, so the prompt is not sent twice.
