# Installation Guide - AI eBay Listing Generator

**For complete beginners. Zero Python experience required.**

## Step 1: Install Python (Windows 11)

1. Go to: https://www.python.org/downloads/
2. Download **Python 3.12** or newer (64-bit)
3. **IMPORTANT**: During install, check the box:  
   ✅ "Add python.exe to PATH"

## Step 2: Download the Project

- Download the entire `ai-ebay-listing-generator` folder
- Place it somewhere easy, e.g. `C:\Users\YourName\Documents\`

## Step 3: Set Up Virtual Environment

Open **Command Prompt** or **PowerShell** and run:

```bash
cd C:\path\to\ai-ebay-listing-generator

python -m venv venv
```

Activate it:

```bash
# Windows:
venv\Scripts\activate

# macOS / Linux:
source venv/bin/activate
```

You should see `(venv)` at the beginning of your prompt.

## Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

This will take 1-3 minutes.

## Step 5: Get Your OpenAI API Key

1. Go to https://platform.openai.com/api-keys
2. Sign in / create account
3. Click "Create new secret key"
4. Copy the key (starts with `sk-`)

## Step 6: Add Your API Key

**Option A (Easiest):**
- Run the app first (`python run.py`)
- Paste your key directly in the app

**Option B:**
- Copy `.env.example` → `.env`
- Open `.env` in Notepad
- Replace the line with your key:
  ```
  OPENAI_API_KEY=sk-your-real-key-here
  ```

## Step 7: Run the Application

```bash
python run.py
```

Or double-click `run.py` on Windows after Python is installed.

## Troubleshooting

**"python is not recognized"**  
→ Reinstall Python and check "Add to PATH"

**"Module not found"**  
→ Make sure you activated the venv and ran `pip install -r requirements.txt`

**No images processed**  
→ Put your images inside the `photos/` folder

**API errors**  
→ Double-check your OpenAI key in the app

---

You're ready to generate professional eBay listings!
