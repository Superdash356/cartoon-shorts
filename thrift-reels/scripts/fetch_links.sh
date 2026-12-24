#!/usr/bin/env bash
# fetch_links.sh OUTDIR URL [URL...]  — download public TikTok/Instagram links through GitHub Actions.
# Needs the cartoon-shorts clone (cwd) and the private key ~/.secrets/dl_key.pem. Saves OUTDIR/1.mp4, 2.mp4, ...
set -e
OUT=$1; shift; mkdir -p "$OUT"
KEY=${DL_KEY:-$HOME/.secrets/dl_key.pem}
W=$(mktemp -d); git fetch -q origin main; git worktree add -q --detach "$W" origin/main
trap 'git worktree remove --force "$W" 2>/dev/null || true; git push -q origin --delete dl-request dl-out 2>/dev/null || true' EXIT
git push -q origin --delete dl-out 2>/dev/null || true
( cd "$W"; printf '%s\n' "$@" > dl-links.txt; git add dl-links.txt; git commit -qm "fetch request"; git push -qf origin HEAD:refs/heads/dl-request )
for i in $(seq 1 40); do
  sleep 10
  if git fetch -q origin +dl-out:refs/remotes/origin/dl-out 2>/dev/null; then
    git show origin/dl-out:status.txt
    for f in $(git ls-tree --name-only origin/dl-out | grep '\.enc$'); do
      git show "origin/dl-out:$f" > "$W/$f"
      openssl smime -decrypt -binary -inform DER -in "$W/$f" -inkey "$KEY" -out "$OUT/${f%.enc}.mp4"
    done
    exit 0
  fi
done
echo "timed out waiting for GitHub"; exit 1
