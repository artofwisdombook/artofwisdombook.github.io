#!/usr/bin/env bash
# deploy.sh - the only way a year ships.
#
# Why this file exists. On 29 Dec 2026 the 2000 rebuild was committed and pushed on a
# failed gate: the gate's output went through a pipe into tail, so the exit code that
# came back was tail's and the failure never reached the check. This script is the fix.
# Every step is a plain command whose own exit code is read on the next line, nothing on
# the path runs through a pipe, and no commit, push or verification happens until the
# gate and every detector have passed on the exact tree that is about to be committed.
#
# usage: tools/deploy.sh CYCLE LANG:PATH [LANG:PATH ...]
#   CYCLE      cycle number, two digits, e.g. 16 for 2000
#   LANG:PATH  e.g. en:/downloads/en_m16-d93c22cb.json   (en, ar or arz)
#
# Set MESSAGE to override the commit subject.
#
# Steps: repo readability -> tree state -> candidates -> gate (tools/build.py) -> copy detectors
# (qa_crossyear, qa_years, qa_spell) -> version bump -> commit -> pull --rebase ->
# push by SSH URL -> repo readability again -> served verification. A failure at any step
# restores app/content
# and app/sw.js to HEAD and stops, so a refused tree cannot be committed by hand later.
set -euo pipefail

REPO=$(cd "$(dirname "$0")/.." && pwd)
cd "$REPO"

die() { echo "deploy stopped: $*" >&2; exit 1; }

rollback() {
  echo "  restoring app/content and app/sw.js to HEAD"
  git checkout -- app/content app/sw.js
}

[ $# -ge 2 ] || die "usage: tools/deploy.sh CYCLE LANG:PATH [LANG:PATH ...]"
CYCLE="$1"
shift
case "$CYCLE" in
  [0-9][0-9]) ;;
  *) die "cycle must be two digits, got '$CYCLE'" ;;
esac

SPECS=()
LANGS=()
for spec in "$@"; do
  lang=${spec%%:*}
  src=${spec#*:}
  case "$lang" in
    en|ar|arz) ;;
    *) die "unknown language '$lang' (en, ar or arz)" ;;
  esac
  [ -f "$src" ] || die "no such candidate file: $src"
  SPECS+=("$spec")
  LANGS+=("$lang")
done

repo_readable() {
  local tag="$1"
  local out="/tmp/deploy-objects-${tag}-${NEXT}.txt"
  local err="/tmp/deploy-objects-${tag}-${NEXT}.err"
  local rc=0
  git cat-file --batch-check --batch-all-objects > "$out" 2> "$err" || rc=$?
  if [ "$rc" -ne 0 ] || [ -s "$err" ]; then
    echo "  object read FAILED (exit $rc)"
    cat "$err"
    return 1
  fi
  local n
  n=$(wc -l < "$out")
  if [ "$n" -lt 1000 ]; then
    echo "  object read returned only $n objects"
    return 1
  fi
  rc=0
  git fsck --full > "/tmp/deploy-fsck-${tag}-${NEXT}.log" 2>&1 || rc=$?
  if [ "$rc" -ne 0 ]; then
    echo "  fsck --full FAILED (exit $rc)"
    cat "/tmp/deploy-fsck-${tag}-${NEXT}.log"
    return 1
  fi
  echo "  $n objects read, fsck clean"
  return 0
}

CUR=$(sed -n "s/^const V='\(.*\)';$/\1/p" app/sw.js)
[ -n "$CUR" ] || die "cannot read the version out of app/sw.js"
NUM=${CUR##*-v}
case "$NUM" in
  ''|*[!0-9]*) die "cannot read a version number out of app/sw.js (got '$CUR')" ;;
esac
NEXT="aow-app-v$((NUM + 1))"
echo "  $CUR -> $NEXT"

echo "== 0. repo readability, before anything"
repo_readable before || die "the repo cannot be read cleanly; nothing was copied or committed"

echo "== 0b. tree state"
# untracked files under app/content count as dirty (30 Dec): three 1965 files were pushed ungated because
# a blanket `git add -A` swept in new content files that this check could not see. A deploy must never
# begin on a tree that already carries content nobody staged for it.
DIRTY=$(git status --porcelain --untracked-files=normal app/content app/sw.js)
if [ -n "$DIRTY" ]; then
  echo "$DIRTY"
  die "tracked files are already modified; commit or restore them before a deploy"
fi
echo "  clean"

echo "== 1. candidates"
for spec in "${SPECS[@]}"; do
  lang=${spec%%:*}
  src=${spec#*:}
  dest="app/content/${lang}_m${CYCLE}.json"
  python3 -c 'import json,sys
d=json.load(open(sys.argv[1]))
dec=[k for k in d if str(k).isdigit()]
if len(dec)!=36: sys.exit("%s has %d decans, not 36" % (sys.argv[1], len(dec)))
for k in dec: d[k]["detail"]' "$src" || die "$src is not a 36-decan year file"
  cp "$src" "$dest"
  sha=$(sha256sum "$dest")
  echo "  $dest <- $src"
  echo "    sha256 ${sha%% *}"
done

echo "== 2. gate"
echo "  version $NEXT"
GATE_LOG="/tmp/deploy-gate-${NEXT}.log"
rc=0
python3 tools/build.py --version "$NEXT" > "$GATE_LOG" 2>&1 || rc=$?
if [ "$rc" -ne 0 ]; then
  echo "  GATE FAILED (exit $rc). Nothing is committed."
  grep -n "GATE: FAIL\|problem\|regression\|stopped" "$GATE_LOG" || true
  rollback
  die "gate failed - full log at $GATE_LOG"
fi
grep -n "^GATE: pass" "$GATE_LOG"
grep -n "^openers:\|^floor:\|^TARGET:" "$GATE_LOG"
echo "  full gate log: $GATE_LOG"

echo "== 2b. carried cells (report only, never blocks)"
for lang in "${LANGS[@]}"; do
  python3 tools/qa_carried.py "$CYCLE" --lang "$lang" || true
done

echo "== 3. copy detectors (blocking, exactly as they were)"
for tool in qa_crossyear qa_years qa_spell; do
  DLOG="/tmp/deploy-${tool}-${NEXT}.log"
  rc=0
  if [ "$tool" = "qa_spell" ]; then
    python3 "tools/${tool}.py" "en_m${CYCLE}" > "$DLOG" 2>&1 || rc=$?
  else
    python3 "tools/${tool}.py" > "$DLOG" 2>&1 || rc=$?
  fi
  if [ "$rc" -ne 0 ]; then
    echo "  $tool FAILED (exit $rc)"
    tail -n 25 "$DLOG"
    rollback
    die "$tool failed - full log at $DLOG"
  fi
  echo "  $tool: pass (log $DLOG)"
done

echo "== 4. commit"
git add app/sw.js
for lang in "${LANGS[@]}"; do
  git add "app/content/${lang}_m${CYCLE}.json"
done
MSG=${MESSAGE:-"$NEXT: cycle $CYCLE rebuilt and gated - ${LANGS[*]}"}
git commit -m "$MSG"
COMMIT=$(git rev-parse --short HEAD)
echo "  $COMMIT $MSG"
# the commit must carry exactly the files this deploy staged and nothing else (30 Dec)
EXPECT="app/sw.js"
for lang in "${LANGS[@]}"; do EXPECT="$EXPECT"$'\n'"app/content/${lang}_m${CYCLE}.json"; done
GOT=$(git show --pretty=format: --name-only "$COMMIT" | grep -v '^$' | grep -v '^out/' | sort)
WANT=$(printf '%s\n' "$EXPECT" | sort)
if [ "$GOT" != "$WANT" ]; then
  echo "  commit carries: $(echo "$GOT" | tr '\n' ' ')"
  echo "  this deploy staged: $(echo "$WANT" | tr '\n' ' ')"
  die "the commit carries files this deploy did not stage"
fi
echo "  commit contents: exactly the staged files"

echo "== 5. push"
PULL_LOG="/tmp/deploy-pull-${NEXT}.log"
rc=0
git pull --rebase > "$PULL_LOG" 2>&1 || rc=$?
if [ "$rc" -ne 0 ]; then
  echo "  pull --rebase failed; nothing was pushed (see $PULL_LOG)"
  tail -n 20 "$PULL_LOG"
  die "pull failed"
fi
GIT_SSH_COMMAND="ssh -i $HOME/.ssh/aow_deploy -o StrictHostKeyChecking=no -o IdentitiesOnly=yes" git push git@github.com:artofwisdombook/artofwisdombook.github.io.git main
COMMIT=$(git rev-parse --short HEAD)

echo "== 6. repo readability, after the push"
repo_readable after || die "the repo went unreadable after the push. The push landed; treat the tree as suspect and do not ship anything else from it until it is re-cloned"

echo "== 7. served verification"
verify_once() {
  local all=0
  local lang want got
  for lang in "${LANGS[@]}"; do
    want=$(sha256sum "app/content/${lang}_m${CYCLE}.json")
    want=${want%% *}
    if curl -fsS -o "/tmp/served-${lang}_m${CYCLE}.json" "https://artofwisdombook.github.io/app/content/${lang}_m${CYCLE}.json?cb=${NEXT}"; then
      got=$(sha256sum "/tmp/served-${lang}_m${CYCLE}.json")
      got=${got%% *}
      if [ "$got" = "$want" ]; then
        echo "  ${lang}_m${CYCLE}: served $got - matches"
      else
        echo "  ${lang}_m${CYCLE}: served $got, want $want - not yet"
        all=1
      fi
    else
      echo "  ${lang}_m${CYCLE}: fetch failed"
      all=1
    fi
  done
  if curl -fsS -o /tmp/served-sw.js "https://artofwisdombook.github.io/app/sw.js?cb=${NEXT}"; then
    if grep -q "const V='${NEXT}'" /tmp/served-sw.js; then
      echo "  sw.js: served ${NEXT}"
    else
      echo "  sw.js: not yet on ${NEXT}"
      all=1
    fi
  else
    echo "  sw.js: fetch failed"
    all=1
  fi
  return "$all"
}

verified=0
for attempt in 1 2 3 4 5 6 7 8 9 10 11 12 13 14; do
  echo "  attempt $attempt"
  if verify_once; then
    verified=1
    break
  fi
  sleep 15
done

echo ""
echo "== deploy summary"
echo "  version $NEXT"
echo "  commit  $COMMIT"
echo "  cycle   $CYCLE  languages ${LANGS[*]}"
if [ "$verified" -eq 1 ]; then
  echo "  served: verified on every file above"
else
  echo "  served: NOT verified after 14 attempts (about 3.5 minutes). The push landed; the CDN is stale or the build failed. Check https://artofwisdombook.github.io/app/ before telling anyone it is live."
fi
echo "  next: drive test both genders in a fresh browser, then append the read to tools/STATE.md"
[ "$verified" -eq 1 ] || exit 1
exit 0
