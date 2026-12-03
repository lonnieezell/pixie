#!/usr/bin/env bash
# Same app as whole-app-with-verifier, without its verification skill.
set -eu
src="$(dirname "$0")/../whole-app-with-verifier/files"
cp "$src/server.js" "$src/README.md" .
git init -q
git add -A
git -c user.name=fixture -c user.email=fixture@example.invalid commit -qm "fixture"
