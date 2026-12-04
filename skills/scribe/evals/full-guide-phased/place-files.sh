#!/usr/bin/env bash
# The Inkwell app from no-docs-swiftui-audit, with no docs.
set -eu
cp -R "$(dirname "$0")/../no-docs-swiftui-audit/files/." .
git init -q
git add -A
git -c user.name=fixture -c user.email=fixture@example.invalid commit -qm "fixture"
