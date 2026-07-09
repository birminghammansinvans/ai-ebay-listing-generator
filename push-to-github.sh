#!/bin/bash
# Push the AI eBay Listing Generator to GitHub
# Run this from the project directory on YOUR machine

echo "Pushing AI eBay Listing Generator to GitHub..."
echo ""

# Make sure we're on the right branch
git branch -M main || true

# Add the correct remote (in case)
git remote remove origin 2>/dev/null || true
git remote add origin https://github.com/birminghammansinvans/ai-ebay-listing-generator.git

# Stage any remaining changes (should be clean)
git add .

# Commit if needed
git commit -m "chore: sync latest free AI updates" || true

# Push
git push -u origin main

echo ""
echo "✅ Done! Check your repo: https://github.com/birminghammansinvans/ai-ebay-listing-generator"
