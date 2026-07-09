"""
Vision + OpenAI processor.
Full implementation (base64 image + OCR to Responses API) will follow.
"""

import base64
import logging
from pathlib import Path
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class VisionProcessor:
    """Handles sending images + OCR hints to OpenAI Vision."""

    def __init__(self, api_key: str, model: str = "gpt-4o"):
        self.api_key = api_key
        self.model = model
        logger.info("VisionProcessor initialized (stub)")

    def _encode_image(self, image_path: Path) -> str:
        """Base64 encode image for OpenAI."""
        try:
            with open(image_path, "rb") as f:
                return base64.b64encode(f.read()).decode("utf-8")
        except Exception as e:
            logger.error(f"Failed to encode image: {e}")
            return ""

    def analyze(
        self,
        image_path: Path,
        ocr_result: Dict[str, Any],
        prompt: str = "",
    ) -> Dict[str, Any]:
        """
        Full version will:
        - Send image + OCR text to OpenAI
        - Use JSON mode
        - Return validated listing dict
        """
        # Stub response for now
        return {
            "success": True,
            "data": {
                "title": f"AI Generated: {image_path.name}",
                "description": "Full vision analysis pending implementation.",
                "confidence_score": 0.72,
            },
            "raw_response": "STUB - vision not yet wired to OpenAI"
        }
