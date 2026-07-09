"""
AI module - Supports multiple providers (FREE first).

Providers:
- gemini: Google Gemini (best free tier with vision)
- ollama: Local Ollama (completely free + private)
- openai: Optional paid fallback
"""

from .listing_generator import ListingGenerator
from .gemini_client import GeminiClient
from .ollama_client import OllamaClient

__all__ = ["ListingGenerator", "GeminiClient", "OllamaClient"]
