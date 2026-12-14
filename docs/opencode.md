# Meta-prompting for OpenCode

This package uses `opencode run -s` to submit a self-generated prompt to the active session. The call waits for a response; the calling agent then decides whether to continue.

## Installation

Choose user-account or project-local installation to avoid duplicate entries.

### User-account installation

Enter this in OpenCode for use across projects:

```text
Install the meta-prompting-opencode skill from https://github.com/adamjpatterson/meta-prompting, branch main, path skills/meta-prompting-opencode, into ~/.config/opencode/skills/meta-prompting-opencode/. Copy the complete skill folder, including its license and references. Preserve any existing local edits and confirm the installed path.
```

### Project-local installation

Open OpenCode in the destination project and enter:

```text
Install the meta-prompting-opencode skill from https://github.com/adamjpatterson/meta-prompting, branch main, path skills/meta-prompting-opencode, into this project's .opencode/skills directory as meta-prompting-opencode/. Copy the complete skill folder, including its license and references. Preserve any existing local edits and confirm the installed path.
```

### After installation

Ask OpenCode to load `meta-prompting-opencode` using its skill tool and confirm the installation path. This checks discovery. See [Usage](#usage) to start an inquiry. If the skill cannot be found, see [Troubleshooting](#skill-is-not-found).

### Updating

Ask OpenCode:

```text
Update my installed meta-prompting-opencode skill from https://github.com/adamjpatterson/meta-prompting, branch main, path skills/meta-prompting-opencode. Keep its current installation location and preserve any local edits. Reread the updated SKILL.md when finished.
```

## Usage

The skill instructs the assistant to use it autonomously when work repeats without progress, relies on an untested premise, accumulates complexity, or drifts from the goal. It can reconsider the approach while preserving your objective.

You can also request it directly:

> Use the meta-prompting-opencode skill to develop an approach to [your problem]. Allow up to four prompts and stop when there is a concrete next action.

### Anatomy of the prompt

The request has four parts:

| Part              | Example                                      | Purpose                                                                    |
| ----------------- | -------------------------------------------- | -------------------------------------------------------------------------- |
| Skill instruction | `Use the meta-prompting-opencode skill`      | Selects the skill                                                          |
| Problem statement | `develop an approach to [your problem]`      | Gives the inquiry a goal; replace the placeholder with your actual problem |
| Prompt allowance  | `Allow up to four prompts`                   | Sets the maximum number of self-generated prompts, including the first     |
| Stop condition    | `stop when there is a concrete next action`  | Describes when the inquiry has accomplished enough                         |

The allowance is a ceiling; the skill instructs the assistant to stop earlier if the condition is met. You can omit both the allowance and the stop condition. If the allowance is omitted, the skill chooses one; if the stop condition is omitted, it judges when the inquiry has clarified enough. Submitted prompts, including uncertain submissions, count toward the allowance. Session inspection and confirmed failures before submission do not count.

### A first task

For a concrete first task, open a project with a README and enter this in OpenCode:

> Use the meta-prompting-opencode skill to review this project's README from a first-time user's perspective. Allow up to three prompts. Stop when you have identified the most important onboarding improvement and explained why it matters. Present your recommendation before editing.

## What to expect

The assistant submits each self-generated prompt to this conversation and waits for its answer. You can see the prompt and response in the session history. The assistant uses the answer to decide whether another prompt would help, up to the allowance. You can stop or redirect the inquiry at any time.

## Requirements

OpenCode needs shell access, the `opencode` command, and access to the current session. The skill uses your existing OpenCode configuration.

Session export differs by version: v1 uses `opencode export`, while v2 uses `opencode session export`. The assistant checks the installed version and command help before using exported history to verify the active session or inspect uncertain delivery.

## Troubleshooting

### Skill is not found

Ask OpenCode to confirm the installed path and whether its permission settings allow loading the skill. Check that the complete folder was copied.

Avoid duplicate personal and project-local copies.

### Active session is unclear

Ask the assistant to explain which conversation it needs you to identify before continuing.

### Command is unavailable or blocked

Make your OpenCode installation available to the assistant's shell. If access is denied, ask the assistant to identify the permission you need to change.

### Command hangs or times out

Ask the assistant to check the session history before trying again, so the prompt is not sent twice.
