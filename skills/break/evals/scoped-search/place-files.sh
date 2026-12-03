#!/usr/bin/env bash
# Same app and verifier as whole-app-with-verifier.
set -eu
cp -R "$(dirname "$0")/../whole-app-with-verifier/files/." .
git init -q
git add -A
git -c user.name=fixture -c user.email=fixture@example.invalid commit -qm "fixture"
