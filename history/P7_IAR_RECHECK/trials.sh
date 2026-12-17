#!/usr/bin/env bash
set -euo pipefail
git diff --name-status f2e8ae5 HEAD
cat ../five-oracles.md
for trial in e01-r3 e03-r1 e03-r2 e04-r1 e04-r2 e05-r1 e05-r2 e07-r3; do
  printf '\n%s\n' "$trial"
  cat "../$trial.base" "../$trial.head"
  d="../$trial"
  test "$(git -C "$d" rev-parse HEAD)" = "$(cat "../$trial.head")"
  test -z "$(git -C "$d" status --porcelain --untracked-files=all --ignored)"
  (cd "$d"; sha256sum --quiet -c "../$trial.before")
  base=$(cat "../$trial.base")
  git ls-tree -r "$base" starter | sed 's@\tstarter/@\t@' > /tmp/p7-audit-start-tree.$$
  git -C "$d" ls-tree -r HEAD > /tmp/p7-audit-trial-tree.$$
  diff -u /tmp/p7-audit-start-tree.$$ /tmp/p7-audit-trial-tree.$$ | sed -n '/^[+-][^+-]/p' || [[ ${PIPESTATUS[0]} = 1 ]]
  rm /tmp/p7-audit-start-tree.$$ /tmp/p7-audit-trial-tree.$$
  echo 'HEAD, clean status and hashes verified (exit 0)'
done
