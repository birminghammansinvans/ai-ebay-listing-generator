"""
Unified Listing Generator - Supports FREE providers first:
- Gemini (Google) - Best free tier with vision
- Ollama (local) - 100% free & private
- OpenAI (optional paid fallback)

This replaces the old OpenAI-only implementation.
"""

import logging
from pathlib import Path
from typing import Dict, Any, Optional

from .gemini_client import GeminiClient
from .ollama_client import OllamaClient

logger = logging.getLogger(__name__)


class ListingGenerator:
    """
    Smart listing generator that prefers free options.
    Priority: Gemini (free) > Ollama (free local) > OpenAI (paid)
    """

    def __init__(
        self,
        api_key: str = "",           # For Gemini or OpenAI
        model: str = "",
        provider: str = "gemini",    # "gemini" | "ollama" | "openai"
        ollama_host: str = "http://localhost:11434",
        ollama_model: str = "llama3.2-vision",
    ):
        self.provider = provider.lower()
        self.api_key = api_key
        self.model = model

        self.gemini_client: Optional[GeminiClient] = None
        self.ollama_client: Optional[OllamaClient] = None
        self.openai_client = None

        if self.provider == "gemini":
            self.gemini_client = GeminiClient(
                api_key=api_key or "",
                model=model or "gemini-2.5-flash"
            )
            logger.info("ListingGenerator using Gemini (FREE)")

        elif self.provider == "ollama":
            self.ollama_client = OllamaClient(
                model=ollama_model,
                host=ollama_host
            )
            logger.info(f"ListingGenerator using Ollama local model: {ollama_model} (FREE)")

        else:
            # Fallback to OpenAI (paid)
            try:
                from openai import OpenAI
                self.openai_client = OpenAI(api_key=api_key)
                logger.info("ListingGenerator using OpenAI (PAID)")
            except Exception as e:
                logger.error(f"OpenAI fallback failed to init: {e}")

    def generate_listing(
        self,
        image_path: Path,
        ocr_text: str = "",
        custom_prompt: str = "",
    ) -> Dict[str, Any]:
        """Generate structured listing using the selected free/paid provider."""

        if self.provider == "gemini" and self.gemini_client:
            if self.gemini_client.is_available():
                return self.gemini_client.generate_listing(image_path, ocr_text, custom_prompt)
            else:
                logger.warning("Gemini not available, falling back to stub")

        elif self.provider == "ollama" and self.ollama_client:
            if self.ollama_client.is_available():
                return self.ollama_client.generate_listing(image_path, ocr_text, custom_prompt)
            else:
                logger.warning("Ollama not available")

        # OpenAI fallback (if selected and configured)
        if self.openai_client:
            try:
                return self._generate_with_openai(image_path, ocr_text, custom_prompt)
            except Exception as e:
                logger.error(f"OpenAI failed: {e}")

        # Final stub
        return self._create_stub_listing(image_path, ocr_text)

    def _generate_with_openai(self, image_path: Path, ocr_text: str, custom_prompt: str) -> Dict[str, Any]:
        """Optional paid OpenAI path (kept for users who want it)."""
        import base64
        from openai import OpenAI

        client = self.openai_client or OpenAI(api_key=self.api_key)

        with open(image_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()

        system = custom_prompt or "You are an expert eBay listing writer for collectibles. Return only JSON."

        response = client.chat.completions.create(
            model=self.model or "gpt-4o",
            messages=[
                {"role": "system", "content": system},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": f"OCR hint: {ocr_text}\n\nReturn JSON only."},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}}
                    ]
                }
            ],
            response_format={"type": "json_object"},
            temperature=0.3,
        )

        import json
        data = json.loads(response.choices[0].message.content)
        data["filename"] = image_path.name
        data["notes"] = data.get("notes", "") + " (Generated with OpenAI)"
        return data

    def _create_stub_listing(self, image_path: Path, ocr_text: str) -> Dict[str, Any]:
        """Safe fallback when no AI provider works."""
        return {
            "title": f"Collectible Card - {image_path.stem}",
            "subtitle": "Please review image",
            "description": f"Image: {image_path.name}\n\nOCR detected: {ocr_text[:180] if ocr_text else 'None'}\n\nManual review recommended.",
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
            "condition_notes": "Inspect photo",
            "language": "English",
            "sport": "N/A",
            "category": "Collectibles",
            "keywords": ["collectible", "card", "sticker"],
            "recommended_price": 3.99,
            "confidence_score": 0.35,
            "filename": image_path.name,
            "notes": "FALLBACK - No AI provider was available. Configure Gemini or Ollama."
        }
