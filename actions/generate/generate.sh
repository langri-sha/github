#!/usr/bin/env bash
set -euo pipefail

fail() {
  echo "::error::$1"
  exit 1
}

generators=()
while read -r generator; do
  case $generator in
    '') continue ;;
    -*) fail "The generator name '$generator' starts with a dash." ;;
    *[[:space:]]*) fail "The generator name '$generator' contains whitespace; list one per line." ;;
  esac
  generators+=("$generator")
done <<< "$GENERATORS"

for generator in "${generators[@]}"; do
  listed=$(dagger generate -l --require-load -f link "$generator")
  [[ -n $listed ]] || fail "The workspace has no generator named '$generator'."
done

generate() {
  local generator
  for generator in "${generators[@]}"; do
    dagger generate -y --require-load "$generator" || return
  done
}

snapshot() {
  git add --all && git write-tree
}

generate
first=$(snapshot)

generate || fail 'The generators fail on their own output.'
second=$(snapshot)

# Dagger records what it resolves in dagger.lock. That includes what the second
# run is the first to load, such as a module version the first run wrote.
if ! git diff --stat --exit-code "$first" "$second" -- :/ ':(exclude)dagger.lock'; then
  fail 'The generators change their own output.'
fi
