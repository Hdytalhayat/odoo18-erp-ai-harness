#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
mkdir -p oca_addons

REPOS=(
    web
    account-financial-reporting
    reporting-engine
    server-ux
)

for repo in "${REPOS[@]}"; do
    target="oca_addons/$repo"
    if [ -d "$target/.git" ]; then
        echo "Skipping $repo (already cloned)"
        continue
    fi
    git clone --depth 1 --branch 18.0 "https://github.com/OCA/$repo.git" "$target"
done
