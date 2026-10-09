# rtk plugin

Turns on [rtk](https://github.com/rtk-ai/rtk) (Rust Token Killer) in Claude
Code — and in LLM-IDE's Agent-engine chats — without editing
`~/.claude/settings.json` by hand. A `PreToolUse` hook on Bash hands each
command to `rtk hook claude`, which rewrites it to its compact rtk equivalent
(`git status` → `rtk git status`), cutting shell output 60–90% before it
reaches the model.

Opt-in and separate from the `skills` plugin: installing the kit does not
rewrite anyone's commands.

## Install

1. Install the binary (the plugin does not install it):

   ```bash
   brew install rtk
   # or: curl -fsSL https://raw.githubusercontent.com/rtk-ai/rtk/refs/heads/master/install.sh | sh
   ```

2. Add the plugin:
   - **Claude Code:** `/plugin marketplace add dnsmalla/agent-kit`, then
     `/plugin install rtk@dnsmalla-skills`, then restart.
   - **LLM-IDE:** Library → Plugins → install `rtk` from the dnsmalla-skills
     marketplace, then turn on **Trust hooks** for it. Applies to Agent-engine
     (Claude) chats with native plugin delivery on (the default): the SDK runs
     the hook and applies the rewrite. The classic engine does not run plugin
     hooks, and with native delivery turned off LLM-IDE's own hook runner
     ignores a hook's rewritten input, so the plugin then does nothing.

3. Check: `rtk gain` shows tokens saved once commands have run.

## Behaviour

- **Never auto-approves.** rtk's own hook answers `permissionDecision:
  "allow"`, which would skip your permission prompts for every command it
  rewrites — `git push --force` included. The wrapper removes that allow, so the
  rewritten command goes through your normal permission rules (and LLM-IDE's
  approval cards). If it can't remove it cleanly, it sends no rewrite at all.
- Only Bash tool calls are rewritten; Claude Code's own Read / Grep / Glob
  tools bypass hooks.
- Without the rtk binary the hook exits quietly and commands run unchanged.
- The hook runs the script through `sh`, so it works even if an install
  (zip, upload) drops the script's executable bit.
- It looks for rtk on `PATH`, then `~/.local/bin`, `/opt/homebrew/bin`,
  `/usr/local/bin` and `~/.cargo/bin`, since hooks often run with a minimal
  `PATH`.
- Don't combine with `rtk init -g`: that installs the same hook in
  `settings.json`, and the command would be offered to rtk twice (harmless,
  but redundant).
