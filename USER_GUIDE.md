# User Guide - AI eBay Listing Generator

## Quick Start

1. Put your collectible images into the `photos/` folder
2. Launch the app: `python run.py`
3. Enter / save your OpenAI API key (first time only)
4. Click **Select Photos Folder** (if not using default)
5. Click **Start Processing**
6. Review logs + exports in `exports/` folder

## GUI Overview

- **Photos Folder**: Where your images live
- **Export Folder**: Where listings are saved
- **API Key**: Your OpenAI key (saved securely)
- **Model**: Choose GPT-4o or cheaper 4o-mini
- **OCR Toggle**: Extract text from cards
- **Vision AI Toggle**: Use image understanding
- **Live Log**: Real-time progress
- **Preview**: Shows current image being processed
- **Export CSV / JSON**: Generate outputs manually

## Best Practices

- Use high-resolution, well-lit images
- Group similar sets in separate folders if desired
- Always review AI output before publishing
- Start with a small test batch (5-10 images)

## Supported File Types

.jpg, .jpeg, .png, .webp, .tif, .tiff

## Output Files

- `ebay_listings_*.csv` — Ready for eBay bulk upload
- `*_archive_*.csv` — Full data for your records
- `*_full_*.json` — Complete structured data per item
- `logs/app.log` — Full debug history

## Next Steps (Coming Soon)

- Full AI Vision + OCR integration
- Automatic image renaming
- Price suggestions based on real market data
- Database history & deduplication
