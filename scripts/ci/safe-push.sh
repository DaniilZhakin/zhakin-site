#!/usr/bin/env bash
# Safely publish an already-created automation commit without force-pushing.
# Usage: scripts/ci/safe-push.sh [target-branch]
set -euo pipefail

target_branch="${1:-${GITHUB_REF_NAME:-main}}"
if ! git check-ref-format --branch "$target_branch" >/dev/null 2>&1; then
  echo "::error::Invalid target branch: $target_branch"
  exit 2
fi

if [ -n "$(git status --porcelain)" ]; then
  echo "::error::Working tree must be clean before safe-push."
  exit 2
fi

remote_ref="refs/remotes/origin/$target_branch"
for attempt in 1 2 3 4; do
  echo "Safe push attempt $attempt/4 to origin/$target_branch"

  if git rev-parse --is-shallow-repository | grep -qx true; then
    git fetch --unshallow origin "$target_branch"
  else
    git fetch origin "$target_branch"
  fi

  upstream="$(git rev-parse FETCH_HEAD)"
  if ! git rebase "$upstream"; then
    git rebase --abort || true
    echo "::error::Rebase conflict while synchronizing with origin/$target_branch; refusing to overwrite remote history."
    exit 1
  fi

  if [ -z "$(git rev-list "$upstream"..HEAD)" ]; then
    echo "No local commits remain to publish."
    exit 0
  fi

  if git push origin "HEAD:refs/heads/$target_branch"; then
    echo "Published automation commit(s) to origin/$target_branch."
    exit 0
  fi

  echo "Push was rejected; refreshing remote before retry."
done

echo "::error::Could not publish after four non-force attempts."
exit 1
