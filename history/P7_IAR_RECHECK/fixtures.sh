#!/usr/bin/env bash
set -eu
tmp=$(mktemp -d)
trap 'chmod -R u+rwX "$tmp"; rm -rf "$tmp"' EXIT
run() {
  local name=$1 expected=$2 pattern=$3 actual=0
  local output="$tmp/result"
  printf '\n%s\n$ python3 -B starter/tools/docs.py --root %q check\n' "$name" "$f"
  python3 -B starter/tools/docs.py --root "$f" check >"$output" 2>&1 || actual=$?
  cat "$output"
  printf 'exit=%s expected=%s\n' "$actual" "$expected"
  if [[ "$actual" != "$expected" ]] || ! rg -q "$pattern" "$output"; then
    echo "MISMATCH, expected pattern: $pattern"
    failures=$((failures+1))
  fi
}
failures=0
f="$tmp/f001"
cp -a starter "$f"
run f001-anchor 0 '0 errors'
sed -i 's|PLAYBOOK.md#выбор-сценария|PLAYBOOK.md|g' "$f/AGENTS.md"
run f001-document 0 '0 errors'
cp starter/AGENTS.md "$f/AGENTS.md"
sed -i 's|PLAYBOOK.md#выбор-сценария|PLAYBOOK.md#wf-08-validate-and-close|g' "$f/AGENTS.md"
run f001-original-negative 1 'ERROR: ACOV-L0-ROUTE AGENTS.md.*workflow selection.*PLAYBOOK.md'
cp starter/AGENTS.md "$f/AGENTS.md"
chmod 000 "$f/docs/development/PLAYBOOK.md"
run f001-unreadable-playbook 2 'SKIPPED: ACOV-UNAVAILABLE .*PLAYBOOK.md'
f="$tmp/f002"
cp -a starter "$f"
printf '# Reviews\n' > "$f/REVIEW_INVENTORY.md"
printf '\n[Reviews](REVIEW_INVENTORY.md)\n' >> "$f/README.md"
run f002-original-control 1 'ERROR: ACOV-L0-ROUTE AGENTS.md.*REVIEW_INVENTORY.md unreachable'
printf '\n[Optional complex anchor](docs/README.md#overview%%2Eextra)\n' >> "$f/PROGRESS.md"
run f002-original-mutation 1 'ERROR: ACOV-L0-ROUTE AGENTS.md.*REVIEW_INVENTORY.md unreachable'
printf '\n[Reviews](../REVIEW_INVENTORY.md)\n' >> "$f/docs/README.md"
run f002-confirmed 0 '0 errors'
cp starter/docs/README.md "$f/docs/README.md"
mkdir -p "$f/project"
printf '# Bridge\n\n[Reviews](../REVIEW_INVENTORY.md)\n' > "$f/project/BRIDGE.md"
printf '\n[Possible route](project/BRIDGE.md#overview%%2Eextra)\n' >> "$f/PROGRESS.md"
run f002-tentative-bridge 2 'SKIPPED: ACOV-UNAVAILABLE AGENTS.md.*REVIEW_INVENTORY.md unknown'
chmod 000 "$f/project/BRIDGE.md"
run f002-unreadable-bridge 2 'SKIPPED: ACOV-UNAVAILABLE AGENTS.md.*REVIEW_INVENTORY.md unknown'
rm "$f/docs/development/BUILD.md"
run f002-error-priority 1 'ERROR: ACOV-NORM-MISSING .*BUILD.md'
echo "mismatches=$failures"
(( failures == 0 ))
