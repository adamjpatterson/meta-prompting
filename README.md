# Meta-prompting

Skills for constructing useful context through self-generated prompts in the active conversation.

## Introduction

This is an experimental skill aimed at exploring how instruction hierarchy influences context. Each message in the conversation is associated with a particular role (system, developer, user, assistant, tool, and so on). These roles carry different levels of authority within the model's instruction hierarchy.

This skill lets the agent submit self-generated prompts under the user role rather than the assistant role. This may give those prompts greater instructional priority than ordinary assistant messages.[^1]

The hypothesis is that the difference in instruction priority may allow the agent to correct unproductive trajectories. However, self-generated prompts may also reinforce a mistaken framing.

[^1]: The presumed increase in instructional priority has not been independently verified and depends on how the host presents queued messages to the model. Whether the host also displays the self-generated prompt to the user varies by client; each guide describes what you will see.

## Choose your agent

- [Codex installation and usage](docs/codex.md)
- [OpenCode installation and usage](docs/opencode.md)
- [Claude Code installation and usage](docs/claude.md)

All packages follow the [Agent Skills specification](https://agentskills.io/specification), with client-specific instructions for Codex, OpenCode, and Claude Code.

### What's included

The skill packages contain these components:

| Component                         | Purpose                                                                         | Included in  |
| --------------------------------- | ------------------------------------------------------------------------------- | ------------ |
| `SKILL.md`                        | Client-specific instructions for composing, delivering, and stopping an inquiry | All packages |
| `references/example.md`           | An illustrative inquiry showing how responses inform subsequent prompts         | All packages |
| `LICENSE`                         | License for the skill package                                                   | All packages |
| `agents/openai.yaml`              | Display and invocation metadata                                                 | Codex        |
| `references/queue-recovery.md`    | Recovery from queue delivery failures                                           | Codex        |
| `references/schedule-recovery.md` | Recovery from scheduling failures                                               | Claude Code  |
| `references/run-recovery.md`      | Recovery from blocked or uncertain synchronous submissions                      | OpenCode     |

## Development

This is an agent-managed project. Development tools and instructions are in [dev/](dev/).

## License

This project is licensed under the [MIT License](LICENSE).
