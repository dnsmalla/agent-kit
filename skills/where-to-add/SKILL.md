---
name: where-to-add
description: Use when adding a new LLM-IDE feature surface (server AI endpoint, UI language, meeting platform, side-panel tab, desktop screen, Host API v1 command, eval case, model family, one-shot prompt, or persisted UI state) to find the exact files that must change.
---

# Where to add X (LLM-IDE)

| I want to… | Touch these files |
|---|---|
| Support new meeting platform | `extension/src/content/caption-scraper.ts` (add reader), `detectPlatform()` |
| Add new AI feature | New server endpoint in `extension/server.mjs` + add to `ALL_ENDPOINTS` (a route owned by one excludable feature: own route module registered in `extension/routes/feature-routes.mjs`) + bump `SERVER_API_VERSION` + add to `REQUIRED_ENDPOINTS` in `extension/src/sidepanel/App.tsx` + new hook under `extension/src/sidepanel/hooks/` (with `language` param + AbortController) |
| Add new UI language | `LANGUAGE_NAMES` in `extension/server.mjs` + `HEADING_LABELS` for questions + LanguageSelector option |
| Change server port | `extension/src/lib/config.ts` default + `extension/server.mjs` `PORT` + CORS origin list |
| Add or change a one-shot prompt | `schema/prompts/<id>.md` (bump `version` on any text change) + `loadPrompt` in the module + `promptRef` on `runClaude` |
| Persist UI state | `chrome.storage.local` via the owning hook; do NOT add new store |
| Add new tab | `TABS` array in `extension/src/sidepanel/App.tsx` + new panel block |
| Persist meeting data | Extend `SavedTranscript` in `extension/src/lib/capture-store.ts`; write in `stopRecording()` |
| Install agent skills into a user project | Auto on New Project / Rebuild via `POST /kb/project/install-skills` (`extension/kb/install-project-skills.mjs`); kit lives in `.skills` |
| Add a desktop screen or section | `ui/screens/<section>/` + `ui/screens/shell/sections.ts`; host commands in `desktop/src-tauri/src/` (registered in `lib.rs`, listed in `build.rs` COMMANDS, granted in `capabilities/default.json`) |
| Add a Host API v1 command | `schema/host-api/v1` + `node scripts/generate-host-api.mjs` + `extension/routes/host-api/` + the web/iOS clients |
| Add an eval case (golden task) | `extension/evals/cases/<family>/<id>.json` (format in `extension/evals/README.md`); a new family also needs an adapter in `extension/evals/adapters.mjs`. `make eval-check` validates (in `make regression`); `make eval MODEL=<id>` runs it against a real model |
| Teach the system a new model, family or price | `schema/models/anthropic-models.json` only (`families`, `fallbackFamily`, `retired`): no code change. Context window and output limit are learned from real turns (`kb/model-facts.mjs`); new models and SDK releases reach the user as LLM updates (`routes/llm-updates.mjs`, Settings → Models) |
