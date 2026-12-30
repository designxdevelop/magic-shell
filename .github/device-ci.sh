#!/usr/bin/env bash
# dxd-ci: ci.yml blood blood
# Only for signed main pushes in the offline DXD device container.
set -euo pipefail
blood pkg fetch
blood check
blood lint
blood test
mkdir -p dist
blood build -o dist/msh
blood build magic_shell_tui.main -o dist/mshell
test -x dist/msh
test -x dist/mshell
