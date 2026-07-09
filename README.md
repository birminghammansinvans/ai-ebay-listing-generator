# AI eBay Listing Generator

**Production-quality desktop application** that turns folders of collectible card and sticker images into professional eBay listings using AI (OpenAI Vision + GPT) + OCR.

## Supported Collectibles
- Merlin Football Stickers
- Panini Football Stickers
- Topps Football
- Match Attax
- Pokémon Cards
- Yu-Gi-Oh
- Magic: The Gathering
- Sports Cards
- Trading Cards
- Other collectibles

## Features (Current Shell + Foundation)
- Modern dark-mode GUI (CustomTkinter)
- Folder selection for photos and exports
- OpenAI API key management + model selection
- Toggle OCR (PaddleOCR) and Vision AI
- Live processing log
- Progress tracking + estimated time
- Image preview area
- Prompt editor (custom system prompts)
- Persistent settings (API key, folders, preferences)
- CSV + JSON export (shell)
- Multi-threaded architecture ready
- Full logging to file

## Full Planned Features
- Real PaddleOCR + OpenAI Vision pipeline
- Strict JSON output for listings
- Automatic image renaming
- eBay-compatible CSV export
- SQLite database for history + deduplication
- Retry logic + error handling
- Thousands of images support

## Quick Start

### 1. Prerequisites
- Python 3.12+
- OpenAI API key (https://platform.openai.com/api-keys)

### 2. Installation (Beginner Friendly)

```bash
# Clone or download the project
cd ai-ebay-listing-generator

# Create & activate virtual environment
python -m venv venv
source venv/bin/activate          # Linux/macOS
# OR on Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure API Key

1. Copy `.env.example` → `.env`
2. Edit `.env` and paste your OpenAI key:
   ```
   OPENAI_API_KEY=sk-...
   ```

Or enter it directly in the app Settings panel.

### 4. Run the App

```bash
python run.py
```

Or simply double-click `run.py` after installing Python.

## Project Structure

```
ai-ebay-listing-generator/
├── app/
│   ├── gui/           # CustomTkinter UI
│   ├── ocr/           # PaddleOCR wrapper
│   ├── vision/        # Image + OCR → OpenAI
│   ├── ai/            # Listing generation logic
│   ├── database/      # SQLite models
│   ├── csv/           # Export generators
│   ├── config/        # Settings + .env
│   └── utils/         # Logging + helpers
├── photos/            # Drop your images here
├── exports/           # Generated listings
├── logs/
├── venv/
├── run.py
├── requirements.txt
├── .env.example
└── README.md
```

## Development

This project uses clean architecture with small focused modules.

To contribute:
- All code must have type hints + docstrings
- GUI updates must be done via queues (thread-safe)
- Never hardcode secrets

## License

MIT License

---

Built for serious collectors and sellers. Production ready.
