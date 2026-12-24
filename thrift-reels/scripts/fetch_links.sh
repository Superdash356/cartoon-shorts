#!/usr/bin/env bash
# fetch_links.sh OUTDIR URL [URL...]  — download public TikTok/Instagram links through GitHub Actions.
# Needs the cartoon-shorts clone (cwd) with push access. Makes a throwaway key pair for this request, so nothing secret is kept in the repo. Saves OUTDIR/1.mp4, 2.mp4, ...
set -e
OUT=$1; shift; mkdir -p "$OUT"
W=$(mktemp -d); K=$(mktemp -d); KEY=$K/key.pem
openssl req -x509 -newkey rsa:3072 -nodes -keyout "$KEY" -out "$K/cert.pem" -days 2 -subj /CN=dl 2>/dev/null
git fetch -q origin main; git worktree add -q --detach "$W" origin/main
trap 'rm -rf "$K"; git worktree remove --force "$W" 2>/dev/null || true; git push -q origin --delete dl-request dl-out 2>/dev/null || true' EXIT
git push -q origin --delete dl-out 2>/dev/null || true
OLD=$(git ls-remote origin refs/heads/dl-out | cut -f1)
( cd "$W"; cp "$K/cert.pem" thrift-reels/dl/cert.pem; printf '%s\n' "$@" > dl-links.txt; git add dl-links.txt thrift-reels/dl/cert.pem; git commit -qm "fetch request"; git push -qf origin HEAD:refs/heads/dl-request )
for i in $(seq 1 40); do
  sleep 10
  if git fetch -q origin +dl-out:refs/remotes/origin/dl-out 2>/dev/null && [ "$(git rev-parse origin/dl-out)" != "$OLD" ]; then
    git show origin/dl-out:status.txt
    for f in $(git ls-tree --name-only origin/dl-out | grep '\.enc$'); do
      git show "origin/dl-out:$f" > "$W/$f"
      openssl smime -decrypt -binary -inform DER -in "$W/$f" -inkey "$KEY" -out "$OUT/${f%.enc}.mp4"
    done
    exit 0
  fi
done
echo "timed out waiting for GitHub"; exit 1
