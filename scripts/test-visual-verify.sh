#!/usr/bin/env bash
# Behavioural test for scripts/visual-verify.sh. Uses a fake npx on PATH, so no
# network, no browser and no Playwright download happen.
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.." || exit 1
REPO="$PWD"
fails=0
fail() { echo "  ✗ $1"; fails=$((fails + 1)); }
ok() { echo "  ✓ $1"; }

TMP="$(mktemp -d "${TMPDIR:-/tmp}/visual-verify-test.XXXXXX")"
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/bin" "$TMP/run"

# Fake npx: logs every call, one line each. Exits FAKE_INSTALL_RC for `playwright install`.
cat > "$TMP/bin/npx" <<'FAKE'
#!/usr/bin/env bash
echo "$*" >> "$FAKE_LOG"
if [ "${3:-}" = "install" ]; then
  echo "fake install error detail" >&2
  exit "${FAKE_INSTALL_RC:-0}"
fi
exit 0
FAKE
chmod +x "$TMP/bin/npx"

# run_script <script args...>: runs visual-verify.sh with the fake npx first on PATH.
run_script() {
  : > "$TMP/npx.log"
  ( cd "$TMP/run" && PATH="$TMP/bin:$PATH" FAKE_LOG="$TMP/npx.log" \
      bash "$REPO/scripts/visual-verify.sh" "$@" ) >"$TMP/out.txt" 2>"$TMP/err.txt"
  return $?
}
shot_line() { grep ' screenshot ' "$TMP/npx.log" | tail -n 1; }

# Case A: --full in the second position must not become the output path.
run_script "http://localhost:3000/merchant" --full
if shot_line | grep -q -- '--full-page' && shot_line | grep -q ' visual-verify.png$' \
   && ! shot_line | grep -q -- ' --full$'; then ok "--full in position 2 is a flag, default output used"
else fail "--full in position 2 was used as the output path: $(shot_line)"; fi

# Case B: explicit output path plus --full.
run_script "http://localhost:3000/merchant" /tmp/merchant.png --full
if shot_line | grep -q -- '--full-page' && shot_line | grep -q ' /tmp/merchant.png$'; then
  ok "explicit out.png with --full"
else fail "explicit out.png + --full wrong: $(shot_line)"; fi

# Case C: flag before the URL.
run_script --full "http://localhost:3000/merchant" shot.png
if shot_line | grep -q -- '--full-page' && shot_line | grep -q ' shot.png$'; then
  ok "--full before the URL"
else fail "--full before the URL wrong: $(shot_line)"; fi

# Case D: no --full means no --full-page.
run_script "https://example.com/" shot.png
if ! shot_line | grep -q -- '--full-page' && shot_line | grep -q ' shot.png$'; then
  ok "no --full, no --full-page"
else fail "plain call wrong: $(shot_line)"; fi

# Case E: unknown flag is a usage error.
run_script "https://example.com/" --bogus; rc=$?
if [ "$rc" -eq 2 ]; then ok "unknown flag exits 2"
else fail "unknown flag exit code was $rc (expected 2)"; fi

# Case F: every npx call uses the pinned Playwright version, never an unpinned package.
run_script "https://example.com/" shot.png
if [ -s "$TMP/npx.log" ] && ! grep -q 'playwright ' "$TMP/npx.log" \
   && grep -q 'playwright@[0-9][0-9.]*' "$TMP/npx.log"; then
  ok "npx calls use a pinned playwright@<version>"
else fail "npx call not pinned: $(cat "$TMP/npx.log")"; fi

# Case G: a failing chromium install is reported, and the run still reaches the screenshot.
: > "$TMP/npx.log"
( cd "$TMP/run" && PATH="$TMP/bin:$PATH" FAKE_LOG="$TMP/npx.log" FAKE_INSTALL_RC=1 \
    bash "$REPO/scripts/visual-verify.sh" "https://example.com/" shot.png ) \
  >"$TMP/out.txt" 2>"$TMP/err.txt"; rc=$?
if [ "$rc" -eq 0 ] && grep -qi 'chromium install failed' "$TMP/err.txt" \
   && grep -q 'fake install error detail' "$TMP/err.txt" && shot_line | grep -q ' screenshot '; then
  ok "chromium install failure is surfaced and screenshot still runs"
else fail "install failure not surfaced (rc=$rc): $(cat "$TMP/err.txt")"; fi

# Case H: no URL is a usage error, and npx is never called.
: > "$TMP/npx.log"
( cd "$TMP/run" && PATH="$TMP/bin:$PATH" FAKE_LOG="$TMP/npx.log" \
    bash "$REPO/scripts/visual-verify.sh" ) >"$TMP/out.txt" 2>"$TMP/err.txt"; rc=$?
if [ "$rc" -eq 2 ] && [ ! -s "$TMP/npx.log" ] && grep -q 'usage:' "$TMP/err.txt"; then
  ok "missing URL exits 2 with usage, no npx call"
else fail "missing URL: rc=$rc, npx log: $(cat "$TMP/npx.log")"; fi

# Case I: PLAYWRIGHT_VERSION overrides the pin for every npx call.
: > "$TMP/npx.log"
( cd "$TMP/run" && PATH="$TMP/bin:$PATH" FAKE_LOG="$TMP/npx.log" PLAYWRIGHT_VERSION=1.50.0 \
    bash "$REPO/scripts/visual-verify.sh" "https://example.com/" shot.png ) >"$TMP/out.txt" 2>"$TMP/err.txt"
if [ -s "$TMP/npx.log" ] && [ -z "$(grep -v 'playwright@1.50.0' "$TMP/npx.log")" ]; then
  ok "PLAYWRIGHT_VERSION override is used for every npx call"
else fail "PLAYWRIGHT_VERSION override not applied: $(cat "$TMP/npx.log")"; fi

# Case J: a successful chromium install prints no failure warning.
: > "$TMP/npx.log"
( cd "$TMP/run" && PATH="$TMP/bin:$PATH" FAKE_LOG="$TMP/npx.log" FAKE_INSTALL_RC=0 \
    bash "$REPO/scripts/visual-verify.sh" "https://example.com/" shot.png ) >"$TMP/out.txt" 2>"$TMP/err.txt"; rc=$?
if [ "$rc" -eq 0 ] && ! grep -qi 'chromium install failed' "$TMP/err.txt"; then
  ok "successful chromium install prints no warning"
else fail "successful install printed a warning (rc=$rc): $(cat "$TMP/err.txt")"; fi

echo
if [ "$fails" -eq 0 ]; then echo "✓ visual-verify tests passed"; exit 0
else echo "✗ $fails visual-verify test failure(s)"; exit 1; fi
