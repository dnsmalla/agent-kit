---
name: app-stack-menu
description: >
  Use when choosing, scaffolding, testing, or launch-checking the tech stack
  for a newly generated app — the curated menu app-forge's Architect picks from,
  each stack with exact scaffold, install, test, build, and launch-check commands.
---

# App Stack Menu

A generated app is only "done" when its tests, build, and launch check have
run and passed. That is only possible when the stack's commands are known in
advance — so the Architect picks from this menu, and every entry fixes the six
things verification needs.

`<app>` below is the target directory's basename; run every command from the
target directory unless the entry says otherwise.

**The target is never empty** — `.forge/` (and any New Project scaffolding) is already there. Scaffolders that
demand an empty directory (`create-vite`, `create-next-app`, `create-expo-app`)
cancel on it, and their `--overwrite` would **delete `.forge/`**. So for those,
scaffold into `.scaffold/` and move the result up:
`<scaffold command with . replaced by .scaffold>` then
`bash -c 'shopt -s dotglob && mv .scaffold/* . && rmdir .scaffold'` (run it
through `bash -c` — `shopt` doesn't exist in zsh, and a half-finished move
leaves files split across both directories). Never pass
`--overwrite`. `uv init`, `npm init`, and `swift package init` work in place. Pin nothing to `latest` in
the generated app's own files — the scaffolder resolves versions once, and the
lockfile it writes is committed.

## Choosing

| Key | Stack | Use when |
|---|---|---|
| `vite-react` | Vite + React + TS | Browser-only app, state in localStorage/IndexedDB, no server |
| `nextjs` | Next.js + TS (App Router) | Web app needing server routes, SSR, or auth in one codebase |
| `fastapi` | FastAPI + SQLite (optional React UI) | Python-leaning API, data/ML logic, or a Python library is the core |
| `node-hono` | Node + Hono + SQLite | Small JSON API or webhook service in TypeScript |
| `python-cli` | Python CLI (uv + Typer) | A command-line tool, script, or batch job |
| `swiftui` | SwiftUI (SwiftPM) | A native macOS app |
| `expo` | Expo (React Native + TS) | A phone app (iOS/Android) |
| `compose` | Docker Compose wrapper | Two or more services that must run together (wraps other entries) |

Tie-breakers, in order: fewest moving parts → a toolchain the probe finds →
the research graph's `K*` stack-fit entries → the user's stated preference
(which, when stated, overrides the first three).

## Toolchain probe

Run the probe for the chosen stack **before Gate 1** and paste the output into
`spec.md` under *Toolchain*. A failing probe is reported before approval — never
discovered mid-build.

| Stack | Probe | Minimum |
|---|---|---|
| `vite-react`, `nextjs`, `node-hono`, `expo` | `node -v && npm -v` | Node 20 |
| `fastapi`, `python-cli` | `uv --version && python3 --version` | Python 3.11 |
| `swiftui` | `swift --version` | Swift 5.9; `swift test` also needs Xcode (XCTest) |
| `compose` | `docker --version && docker info >/dev/null` | a running daemon |

## Stacks

### Vite + React + TS (`vite-react`)
- **Scaffold:** `npm create vite@latest .scaffold -- --template react-ts`, then move up (see above)
- **Install:** `npm install && npm install -D vitest @testing-library/react @testing-library/jest-dom jsdom`; add `"test": "vitest run"` to `package.json` scripts and `test: { environment: 'jsdom' }` to `vite.config.ts`
- **Test:** `npm test`
- **Build:** `npm run build`
- **Launch check:** `node_modules/.bin/vite preview --host 127.0.0.1 --port 4173 --strictPort` → `curl -fsS http://127.0.0.1:4173/` returns 200 and the HTML contains the app's root element (`--host` matters: on macOS the default binds `::1`)

### Next.js + TS (`nextjs`)
- **Scaffold:** (into `.scaffold`, then move up) `npx create-next-app@latest .scaffold --ts --eslint --app --src-dir --use-npm --no-tailwind --import-alias "@/*" --yes`
- **Install:** `npm install -D vitest @vitejs/plugin-react jsdom @testing-library/react`; add `"test": "vitest run"`
- **Test:** `npm test`
- **Build:** `npm run build`
- **Launch check:** `node_modules/.bin/next start -H 127.0.0.1 -p 3000` → `curl -fsS http://127.0.0.1:3000/` returns 200; if the app has an API route, also curl `/api/health` (add one returning `{"ok":true}`)

### FastAPI + SQLite (`fastapi`)
- **Scaffold:** `uv init --app --name <app> .` then create `app/main.py` with `app = FastAPI()` and `GET /health → {"ok": true}`
- **Install:** `uv add fastapi "uvicorn[standard]" sqlmodel && uv add --dev pytest httpx`
- **Test:** `uv run pytest -q` (use `fastapi.testclient.TestClient`; SQLite in a tmp path per test)
- **Build:** `uv run python -m compileall -q app`
- **Launch check:** `uv run uvicorn app.main:app --port 8000` → `curl -fsS http://127.0.0.1:8000/health`
- **With a UI:** put a `vite-react` app in `web/` and run that entry's test/build/launch too; point it at the API with `VITE_API_URL`.

### Node + Hono + SQLite (`node-hono`)
- **Scaffold:** `npm init -y && npm pkg set type=module` then create `src/app.ts` (exports the Hono `app`, includes `GET /health`) and `src/index.ts` (serves it with `@hono/node-server` on `PORT` or 8787)
- **Install:** `npm install hono @hono/node-server better-sqlite3 && npm install -D typescript tsx @types/node @types/better-sqlite3 && npx tsc --init --module nodenext --moduleResolution nodenext --target es2022 --strict`
- **Test:** `node --import tsx --test tests/*.test.ts` (call `app.request('/health')` directly — no port needed)
- **Build:** `npx tsc --noEmit`
- **Launch check:** `npx tsx src/index.ts` → `curl -fsS http://127.0.0.1:8787/health`

### Python CLI (`python-cli`)
- **Scaffold:** `uv init --package --name <app> .`
- **Install:** `uv add typer && uv add --dev pytest`
- **Test:** `uv run pytest -q` (use `typer.testing.CliRunner`)
- **Build:** `uv build`
- **Launch check:** `uv run <app> --help` exits 0 and lists every command in the spec

### SwiftUI (`swiftui`)
- **Scaffold:** `swift package init --type executable --name <App>`; set `platforms: [.macOS(.v14)]` in `Package.swift`; split into a library target `<App>Core` (logic, tested) and the executable (`@main` SwiftUI `App`)
- **Install:** none (SwiftPM resolves on build)
- **Test:** `swift test` — test `<App>Core`; needs Xcode. With Command Line Tools only, say so in `verify.md` and rely on the build
- **Build:** `swift build`
- **Launch check:** `swift build -c release` succeeds and `.build/release/<App>` exists; a GUI launch is not automated — state that in `verify.md`

### Expo (`expo`)
- **Scaffold:** `npx create-expo-app@latest .scaffold --template blank-typescript --yes`, then move up
- **Install:** `npx expo install jest-expo jest @types/jest -- --save-dev`; add `"test": "jest"` and `"jest": { "preset": "jest-expo" }` to `package.json`
- **Test:** `npm test`
- **Build:** `npx tsc --noEmit`
- **Launch check:** `npx expo export --platform ios --output-dir dist` succeeds and writes `dist/`; running on a device is not automated — state that in `verify.md`

### Docker Compose wrapper (`compose`)
- **Scaffold:** one directory per service, each scaffolded from its own menu entry; a `Dockerfile` per service; `compose.yaml` at the root with a `healthcheck` per service
- **Install:** per service
- **Test:** each service's own **Test** command
- **Build:** `docker compose build`
- **Launch check:** `docker compose up -d --wait` → curl each service's health URL → `docker compose down`

## Launch checks — procedure

A launch check proves the app starts **and does its core job once**, not just
that it compiles. After the stack's check below, run the spec's primary
acceptance criterion end to end on a small sample (e.g. a CLI that builds a
site: run it on 2–3 sample files and check the output exists and contains
what the criterion says). `--help` alone proves only that it imports. For a
browser-only app with no automated browser available, the core-job proof is
an integration test that renders the root component (jsdom) and drives the
primary flow — name that test in `verify.md`.

1. Start the server **in the background**, capturing its output to a log file.
   Start the binary itself (`node_modules/.bin/<tool>`, `uv run …`), not via
   `npx` — with `npx` the PID you hold is a wrapper, and killing it can leave
   the real server running. Bind `127.0.0.1` explicitly.
2. Poll the health URL once a second for **up to 30 s**.
3. Record the curl result (status and first line of body) in `verify.md`.
4. **Always stop the server** afterwards (kill its PID / `docker compose down`),
   even when the check failed. Never leave a process running.
5. A port already in use is an environment problem: pick the next free port
   and say so — don't kill a process you didn't start.
6. If the environment forbids it — a sandbox refuses to bind a port or launch
   a browser (`Operation not permitted`, EPERM) — record the check under
   *Not automated* in `verify.md` with the exact error and the command the user
   can run themselves. Never disable a sandbox or bypass a permission prompt
   to make a check pass.

## Off-menu

An off-menu stack (Django, Rails, Flutter, Go, …) is allowed only when the
spec's *Stack* section says **why no menu entry fits**, and names its own
scaffold, test, build, and launch-check commands in the same six-field shape
as above. Its verification then covers only those commands; `verify.md` says
the stack was off-menu. The user sees this at Gate 1.
