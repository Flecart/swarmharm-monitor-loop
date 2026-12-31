#!/usr/bin/env bash
# One manual sync of the 29 December 2026 ACL manuscript.
# Git handles authentication. Supply a token only at the Git password prompt.
set -euo pipefail

fail_sync() {
    printf '%s\n' "$1" >&2
    exit 1
}
[ "$#" -eq 0 ] || fail_sync 'Run without arguments. Use the Git password prompt for authentication.'
umask 077
cd -- "$(dirname -- "$0")/overleaf"
base=755110296ceb0fc987c0207c5ebfcc66ae221d44
draft=8d282fe0bf017067b393e645d8c83e4b7b428a0e
project=https://git@git.overleaf.com/6b2946f62a71503dacf0fe8f
if [[ $(git remote get-url --all origin) != "$project" ||
      $(git remote get-url --all --push origin) != "$project" ]]; then
    fail_sync 'The project URL has changed. Check the destination before sending anything.'
fi
status=$(git status --porcelain --untracked-files=normal)
if [[ $(git rev-parse --verify HEAD) != "$draft" ||
      $(git rev-parse --verify "$draft^") != "$base" || -n "$status" ]]; then
    fail_sync 'The local draft has changed. Review it before pushing.'
fi
git diff --check "$base" "$draft"

fetch_paper() {
    git -c http.followRedirects=false fetch --quiet --no-tags --no-recurse-submodules origin refs/heads/main:refs/remotes/origin/main
    live=$(git rev-parse --verify refs/remotes/origin/main)
}
fetch_paper
if [ "$live" = "$base" ]; then
    git -c http.followRedirects=false -c push.followTags=false push origin "$draft:refs/heads/main"
    fetch_paper
fi
if [ "$live" = "$draft" ]; then
    git diff --exit-code --quiet "$draft" refs/remotes/origin/main
    printf 'Verified Overleaf main at %s.\n' "$live"
elif git merge-base --is-ancestor "$draft" "$live"; then
    printf 'Overleaf already contains this draft and later edits. The latest commit is %s.\n' "$live"
elif [ "$(git rev-parse "$live^{tree}")" = "$(git rev-parse "$draft^{tree}")" ]; then
    printf 'Overleaf has the same project files at commit %s.\n' "$live"
else
    printf 'Overleaf main is at %s.\n' "$live" >&2
    fail_sync 'The live manuscript differs from the expected version. Reconcile the edits before pushing.'
fi
