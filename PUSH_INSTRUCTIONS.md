# How to Push to Your GitHub Repo

This project is fully prepared. You just need to push it from **your own computer** (where GitHub is authenticated).

## Recommended: Use the helper script

```bash
cd ai-ebay-listing-generator
./push-to-github.sh
```

## Manual steps (if the script doesn't work)

1. Make sure you are in the project folder:
   ```bash
   cd ai-ebay-listing-generator
   ```

2. Rename branch to main (already done) and push:

   ```bash
   git branch -M main
   git remote remove origin 2>/dev/null || true
   git remote add origin https://github.com/birminghammansinvans/ai-ebay-listing-generator.git
   git push -u origin main
   ```

3. If it asks for username/password:
   - Use your **GitHub username**
   - Use a **Personal Access Token (PAT)** as the password (not your GitHub password)

   How to create a PAT:
   - Go to: https://github.com/settings/tokens
   - Generate new token (classic)
   - Select `repo` scope
   - Copy the token and paste it when asked for password

## After pushing

Visit: https://github.com/birminghammansinvans/ai-ebay-listing-generator

You should see all commits and files.

## What was committed

- Full folder structure
- Professional GUI (CustomTkinter)
- Configuration system
- FREE AI support:
  - Google Gemini (best free tier)
  - Ollama (100% free + local)
  - OpenAI as optional fallback
- Documentation
