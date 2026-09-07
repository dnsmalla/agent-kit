# Provenance

Vendored third-party skill. Do not treat it as first-party content — refresh it
by re-vendoring, not by editing in place.

| | |
|---|---|
| **Upstream** | the `html-slides` distribution, unpacked as `html-slides-1.1.1/` |
| **Version** | 1.1.1 |
| **License** | MIT, per the distribution's own `README.md`. That README names no copyright holder and ships no `LICENSE` file, so there is no upstream notice text to reproduce here. |
| **Vendored** | 2026-09-07 |

The distribution's outer `README.md` and `install.sh` are deliberately not
vendored: this repo has its own installer and marketplace plugin.

## Local changes

Everything else is byte-for-byte upstream. Record every new deviation here and
in the repo `CHANGELOG.md`.

1. **`SKILL.md`, *Building a new deck* step 1.** Upstream hardcoded
   `SKILL=~/.claude/skills/html-slides`. That path does not exist on a
   marketplace-plugin install — this repo's primary install route — so the
   template is located by searching for itself instead. The search takes the
   **newest** match (`ls -t`) because a plugin cache keeps every version it has
   fetched side by side, and it hard-fails when nothing matches rather than
   leaving `$SKILL` set to `.`. The guard checks the *filename*, not just
   existence: GNU `xargs` runs its utility even on empty input (hence `-0r`),
   and a bare existence test would accept the cwd file that then comes back.
2. **`reference/blocks.md`, `reference/from-image.md`.** The same two hardcoded
   paths, replaced by a pointer to that snippet.
3. **`reference/pptx.md`.** Upstream used `$SKILL` six times without ever
   defining it, and a `.pptx` job never runs step 1. Now points at the snippet.
