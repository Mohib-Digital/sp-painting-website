#!/usr/bin/env bash
# Builds the public GitHub Pages folder (_site) from the repo.
# Only design samples and the logo are published — docs/, CLAUDE.md and tools/ stay in the repo only.
set -euo pipefail
cd "$(dirname "$0")/.."
rm -rf _site
mkdir -p _site/assets
cp index.html robots.txt .nojekyll _site/
cp -R samples _site/samples
cp -R assets/logo _site/assets/logo
echo "Built _site:"
find _site -type f | sort
