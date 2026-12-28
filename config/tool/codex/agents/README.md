# Codex agents

The `.toml` files here are generated from the Claude agents in `config/tool/claude/agents/`, the one source. Do not edit them. Change or add an agent there, then run:

```bash
scripts/gen-codex-agents.sh
```

`scripts/validate.sh` fails when a file here is out of date. Codex loads only the `.toml` files.

The agents, what each is for, their contract and their verdicts are in the README of the Claude agents. Two things differ in Codex:

- **The limits are instructions, not enforced.** A Codex subagent always runs in the main session's sandbox, and its file cannot name tools or a turn limit. Start the session itself read-only when an agent must not be able to write.
- **The model is the session's.**
