"""
Ollama Client - 100% FREE & PRIVATE local vision + LLM
Requires Ollama running locally: https://ollama.com

Recommended models (2026):
- llama3.2-vision
- qwen2.5-vl:7b
- moondream
- minicpm-v:8b
"""

import logging
from pathlib import Path
from typing import Dict, Any
import json
import base64

logger = logging.getLogger(__name__)

try:
    import ollama
except ImportError:
    ollama = None


class OllamaClient:
    """Completely free local vision model via Ollama."""

    def __init__(self, model: str = "llama3.2-vision", host: str = "http://localhost:11434"):
        self.model = model
        self.host = host
        self.client = None

        if ollama is None:
            logger.warning("ollama package not installed. Run: pip install ollama")
            return

        try:
            self.client = ollama.Client(host=host)
            # Quick health check
            models = self.client.list()
            logger.info(f"Ollama connected. Model selected: {model}")
        except Exception as e:
            logger.warning(f"Could not connect to Ollama at {host}: {e}")
            self.client = None

    def is_available(self) -> bool:
        return self.client is not None

    def generate_listing(
        self,
        image_path: Path,
        ocr_text: str = "",
        custom_prompt: str = "",
    ) -> Dict[str, Any]:
        """Generate listing using local vision model."""
        if not self.is_available():
            return self._fallback_response(image_path, ocr_text, "Ollama not running or not installed")

        try:
            # Read image as base64
            with open(image_path, "rb") as f:
                img_b64 = base64.b64encode(f.read()).decode("utf-8")

            system = custom_prompt or self._default_prompt()

            prompt = (
                f"{system}\n\n"
                f"OCR TEXT (verify with image):\n{ocr_text or 'No OCR'}\n\n"
                "Analyze the image and return ONLY valid JSON with these keys:\n"
                "title, subtitle, description, manufacturer, collection, set, year, player, team, league, "
                "card_number, sticker_number, rarity, variant, condition_estimate, condition_notes, language, "
                "sport, category, keywords (list), recommended_price (float), confidence_score (0-1), filename, notes"
            )

            response = self.client.chat(
                model=self.model,
                messages=[
                    {"role": "system", "content": system},
                    {
                        "role": "user",
                        "content": prompt,
                        "images": [img_b64]
                    }
                ],
                options={"temperature": 0.2}
            )

            text = response.get("message", {}).get("content", "").strip()

            # Extract JSON
            import re
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group(0))
            else:
                data = json.loads(text)

            data["filename"] = image_path.name
            data["notes"] = (data.get("notes", "") + " (Generated locally with Ollama - FREE & PRIVATE)").strip()
            data["confidence_score"] = float(data.get("confidence_score", 0.78))

            logger.info(f"Ollama generated listing for {image_path.name} using {self.model}")
            return data

        except Exception as e:
            logger.error(f"Ollama generation failed: {e}")
            return self._fallback_response(image_path, ocr_text, str(e))

    def _default_prompt(self) -> str:
        return (
            "You are an expert at writing eBay listings for collectible cards and stickers "
            "(Merlin, Panini, Topps, Pokémon, Yu-Gi-Oh, Magic, sports cards). "
            "Be accurate, honest about condition, and optimize titles for search (max 80 chars). "
            "Return ONLY the JSON object."
        )

    def _fallback_response(self, image_path: Path, ocr_text: str, error: str) -> Dict[str, Any]:
        return {
            "title": f"Collectible Card - {image_path.stem}",
            "subtitle": "Local AI generation failed",
            "description": f"File: {image_path.name}\n\nOCR: {ocr_text[:200] if ocr_text else 'N/A'}\n\nPlease review photo carefully.",
            "manufacturer": "Unknown",
            "collection": "Collectibles",
            "set": "Unknown",
            "year": "",
            "player": "",
            "team": "",
            "league": "",
            "card_number": "",
            "sticker_number": "",
            "rarity": "Common",
            "variant": "",
            "condition_estimate": "Good",
            "condition_notes": "Review image",
            "language": "English",
            "sport": "N/A",
            "category": "Trading Cards",
            "keywords": ["collectible", "card"],
            "recommended_price": 4.50,
            "confidence_score": 0.35,
            "filename": image_path.name,
            "notes": f"FALLBACK: {error} (Ollama)"
        }
