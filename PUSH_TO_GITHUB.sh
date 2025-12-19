#!/bin/bash
# Push to GitHub (run on machine with GitHub CLI or git credentials configured)

set -e

echo "🚀 Pushing eternal-orisa-loom v8 to GitHub..."
echo ""

cd "$(dirname "$0")"

# Verify repo is clean
if [ -z "$(git status --porcelain)" ]; then
    echo "✓ Git status clean"
else
    echo "⚠️  Uncommitted changes detected"
    git status
    exit 1
fi

# Show what we're pushing
echo "📦 Pushing:"
git log --oneline -1
echo ""
echo "📊 Files: $(git ls-files | wc -l)"
echo ""

# Push to main
echo "Pushing to main..."
git push -u origin main

echo ""
echo "✓ Pushed to: https://github.com/jbino85/eternal-orisa-loom"
echo ""
echo "Next:"
echo "  1. Create empty repo on GitHub (if not exists)"
echo "  2. No need to add README, LICENSE, .gitignore (we have them)"
echo "  3. Share link: https://github.com/jbino85/eternal-orisa-loom"
