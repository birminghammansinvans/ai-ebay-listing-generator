"""
Google Gemini Client - Best FREE tier alternative (2026)
Excellent vision + structured output support.
Get key: https://aistudio.google.com/app/apikey
"""

import logging
from pathlib import Path
from typing import Dict, Any, Optional
import base64

logger = logging.getLogger(__name__)

try:
    import google.generativeai as genai
except ImportError:
    genai = None


class GeminiClient:
    """Free Gemini API client with vision support."""

    def __init__(self, api_key: str, model: str = "gemini-2.5-flash"):
        self.api_key = api_key
        self.model_name = model
        self.model = None

        if not api_key or api_key.startswith("your-"):
            logger.warning("Gemini API key not configured")
            return

        if genai is None:
            logger.error("google-generativeai not installed. Run: pip install google-generativeai")
            return

        try:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel(model)
            logger.info(f"Gemini client initialized with model: {model}")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini: {e}")

    def is_available(self) -> bool:
        return self.model is not None

    def generate_listing(
        self,
        image_path: Path,
        ocr_text: str = "",
        custom_prompt: str = "",
    ) -> Dict[str, Any]:
        """Generate structured eBay listing using Gemini vision."""
        if not self.is_available():
            return self._fallback_response(image_path, ocr_text, "Gemini not configured")

        try:
            # Load and prepare image
            image_data = self._load_image_for_gemini(image_path)

            system_prompt = custom_prompt or self._default_prompt()

            prompt = [
                system_prompt,
                f"\n\nOCR TEXT HINT (use only as reference, verify with image):\n{ocr_text or 'None'}\n\n",
                "Now analyze the image and return ONLY a valid JSON object with these exact keys:\n"
                "title, subtitle, description, manufacturer, collection, set, year, player, team, league, "
                "card_number, sticker_number, rarity, variant, condition_estimate, condition_notes, "
                "language, sport, category, keywords (array), recommended_price (number), confidence_score (0-1), filename, notes"
            ]

            response = self.model.generate_content(
                [prompt, image_data],
                generation_config={
                    "temperature": 0.3,
                    "response_mime_type": "application/json",
                }
            )

            text = response.text.strip()

            # Clean and parse JSON
            import json, re
            text = re.sub(r'^```json\s*|\s*```$', '', text, flags=re.MULTILINE).strip()

            data = json.loads(text)
            data["filename"] = image_path.name
            data["notes"] = data.get("notes", "") + " (Generated with Gemini - FREE)"
            data["confidence_score"] = float(data.get("confidence_score", 0.85))

            logger.info(f"Gemini generated listing for {image_path.name}")
            return data

        except Exception as e:
            logger.error(f"Gemini generation failed: {e}")
            return self._fallback_response(image_path, ocr_text, str(e))

    def _load_image_for_gemini(self, path: Path):
        """Prepare image for Gemini."""
        try:
            with open(path, "rb") as f:
                image_bytes = f.read()
            return {
                "mime_type": "image/jpeg" if path.suffix.lower() in [".jpg", ".jpeg"] else "image/png",
                "data": image_bytes
            }
        except Exception as e:
            logger.error(f"Failed to load image for Gemini: {e}")
            raise

    def _default_prompt(self) -> str:
        return (
            "You are an expert eBay listing writer specializing in collectible trading cards, "
            "football stickers, Pokémon, Yu-Gi-Oh, Magic, and sports memorabilia.\n\n"
            "Analyze the provided image carefully. Use the OCR text only as a hint — always verify "
            "against the actual image. Correct OCR errors.\n\n"
            "Generate a professional, search-optimized eBay listing.\n"
            "Title must be ≤80 characters. Be honest about condition. No keyword stuffing.\n"
            "Return ONLY the JSON object. No explanations or markdown."
        )

    def _fallback_response(self, image_path: Path, ocr_text: str, error: str) -> Dict[str, Any]:
        return {
            "title": f"Collectible - {image_path.stem}",
            "subtitle": "See description",
            "description": f"Image: {image_path.name}\nOCR hint: {ocr_text[:150] if ocr_text else 'N/A'}\n\nError during AI generation: {error}",
            "manufacturer": "Unknown",
            "collection": "Trading Cards",
            "set": "Unknown",
            "year": "Unknown",
            "player": "Unknown",
            "team": "Unknown",
            "league": "",
            "card_number": "",
            "sticker_number": "",
            "rarity": "Common",
            "variant": "",
            "condition_estimate": "Good",
            "condition_notes": "Please verify from photo",
            "language": "English",
            "sport": "N/A",
            "category": "Collectibles",
            "keywords": ["collectible", "card", "sticker"],
            "recommended_price": 3.99,
            "confidence_score": 0.4,
            "filename": image_path.name,
            "notes": f"FALLBACK (Gemini failed): {error}"
        }
