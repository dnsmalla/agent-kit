#!/usr/bin/env bash
# Behavioural test for scripts/visual-verify.sh. npx is stubbed on PATH, so no
# browser or network is needed. Run: bash tests/visual_verify.sh
set -u

KIT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SCRIPT="$KIT_ROOT/scripts/visual-verify.sh"
fails=0
err() { printf 'FAIL: %s\n' "$*" >&2; fails=$((fails + 1)); }

TMP="$(mktemp -d "${TMPDIR:-/tmp}/visual-verify-test.XXXXXX")"
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/bin" "$TMP/work"

# Fake npx: logs its argv, one line per call. Fails on `install` when VV_INSTALL_FAIL is set.
cat > "$TMP/bin/npx" <<'STUB'
#!/usr/bin/env bash
printf '%s\n' "$*" >> "$VV_LOG"
case "$*" in
  *" install "*)
    if [ -n "${VV_INSTALL_FAIL:-}" ]; then echo "install boom" >&2; exit 1; fi ;;
esac
exit 0
STUB
chmod +x "$TMP/bin/npx"

# run <args...>: run the script from an empty work dir with the stub first on PATH.
# Sets $rc (exit status) and writes combined output to $TMP/out and npx argv to $TMP/log.
run() {
  : > "$TMP/log"; : > "$TMP/out"
  (cd "$TMP/work" && PATH="$TMP/bin:$PATH" VV_LOG="$TMP/log" bash "$SCRIPT" "$@") >"$TMP/out" 2>&1
  rc=$?
}
shot() { grep -E 'playwright(@[^ ]*)? screenshot' "$TMP/log"; }

# A: --full in the second position must not become the output path.
run http://x/merchant --full
[ "$rc" -eq 0 ] || err "A: exit $rc, expected 0"
shot | grep -q -- '--full-page' || err "A: --full-page missing from screenshot call"
shot | grep -q 'http://x/merchant visual-verify.png$' || err "A: wrong url/output: $(shot)"
[ -e "$TMP/work/--full" ] && err "A: a file named --full was created"

# B: --full first, explicit output path.
run --full http://x/merchant shot.png
shot | grep -q -- '--full-page' || err "B: --full-page missing"
shot | grep -q 'http://x/merchant shot.png$' || err "B: wrong url/output: $(shot)"

# C: no --full, explicit output path.
run http://x/merchant shot.png
shot | grep -q -- '--full-page' && err "C: --full-page set without --full"
shot | grep -q 'http://x/merchant shot.png$' || err "C: wrong url/output: $(shot)"

# D: usage errors exit 2 and never reach npx.
run
[ "$rc" -eq 2 ] || err "D: no args exit $rc, expected 2"
run http://x a.png b.png
[ "$rc" -eq 2 ] || err "D: extra positional exit $rc, expected 2"
run http://x --fulll
[ "$rc" -eq 2 ] || err "D: unknown flag exit $rc, expected 2"
[ -s "$TMP/log" ] && err "D: npx was called on a usage error"

# F: every Playwright call is pinned to an exact version.
run http://x/merchant
grep -qE -- '--yes playwright@[0-9]+\.[0-9]+\.[0-9]+ (install|screenshot)' "$TMP/log" \
  || err "F: no pinned playwright@X.Y.Z call in: $(cat "$TMP/log")"
grep -qE -- '--yes playwright (install|screenshot)' "$TMP/log" \
  && err "F: an unpinned playwright call is still present"

# G: a failed chromium install is reported, and the screenshot still runs.
VV_INSTALL_FAIL=1 run http://x/merchant
grep -q 'warning: chromium install failed' "$TMP/out" || err "G: no install warning in output"
grep -q 'install boom' "$TMP/out" || err "G: install stderr was not surfaced"
shot | grep -q 'screenshot' || err "G: screenshot step did not run after install failure"

# H: a successful chromium install prints no warning, and the run reports its output file.
run http://x/merchant shot.png
grep -q 'warning' "$TMP/out" && err "H: install warning printed on a successful install"
grep -q 'screenshot: shot.png' "$TMP/out" || err "H: success line does not report the output file"

echo
if [ "$fails" -eq 0 ]; then echo "✓ visual-verify tests passed"; exit 0
else echo "✗ $fails visual-verify test failure(s)"; exit 1; fi
