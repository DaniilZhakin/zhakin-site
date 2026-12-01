#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
HELPER="$ROOT/scripts/ci/safe-push.sh"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

git config --global user.name "Safe Push Integration Test"
git config --global user.email "safe-push-test@example.invalid"

git init --bare "$TMP/remote.git" >/dev/null
git clone "$TMP/remote.git" "$TMP/seed" >/dev/null 2>&1
cd "$TMP/seed"
git checkout -b main >/dev/null 2>&1
printf 'base\n' > shared.txt
git add shared.txt
git commit -m "seed" >/dev/null
git push -u origin main >/dev/null 2>&1

# Non-conflicting concurrent update: helper must rebase and preserve both commits.
git clone "$TMP/remote.git" "$TMP/writer" >/dev/null 2>&1
git clone "$TMP/remote.git" "$TMP/concurrent" >/dev/null 2>&1
cd "$TMP/writer"
git checkout main >/dev/null 2>&1
printf 'writer\n' > writer.txt
git add writer.txt
git commit -m "writer update" >/dev/null
cd "$TMP/concurrent"
git checkout main >/dev/null 2>&1
printf 'concurrent\n' > concurrent.txt
git add concurrent.txt
git commit -m "concurrent update" >/dev/null
git push origin main >/dev/null 2>&1
cd "$TMP/writer"
bash "$HELPER" main >/dev/null
git fetch origin main >/dev/null 2>&1
git merge-base --is-ancestor HEAD origin/main
git show origin/main:writer.txt | grep -qx writer
git show origin/main:concurrent.txt | grep -qx concurrent

# Conflicting concurrent update: helper must stop and never overwrite remote.
git clone "$TMP/remote.git" "$TMP/conflict-writer" >/dev/null 2>&1
git clone "$TMP/remote.git" "$TMP/conflict-peer" >/dev/null 2>&1
cd "$TMP/conflict-writer"
git checkout -b conflict-test main >/dev/null 2>&1
printf 'writer-conflict\n' > shared.txt
git add shared.txt
git commit -m "writer conflicting update" >/dev/null
git push -u origin conflict-test >/dev/null 2>&1
cd "$TMP/conflict-peer"
git fetch origin conflict-test >/dev/null 2>&1
git checkout -b conflict-test origin/conflict-test >/dev/null 2>&1
printf 'peer-conflict\n' > shared.txt
git add shared.txt
git commit -m "peer conflicting update" >/dev/null
git push origin conflict-test >/dev/null 2>&1
cd "$TMP/conflict-writer"
if bash "$HELPER" conflict-test >/dev/null 2>&1; then
  echo "FAIL: helper unexpectedly accepted a rebase conflict" >&2
  exit 1
fi
git fetch origin conflict-test >/dev/null 2>&1
test "$(git show origin/conflict-test:shared.txt)" = "peer-conflict"
if git merge-base --is-ancestor HEAD origin/conflict-test; then
  echo "FAIL: conflicting local commit unexpectedly reached remote" >&2
  exit 1
fi

echo "PASS: non-fast-forward retry preserves both commits; rebase conflict fails closed."
