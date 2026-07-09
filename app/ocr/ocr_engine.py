"""
PaddleOCR wrapper.
Currently a production stub - full implementation in later phase.
"""

import logging
from pathlib import Path
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class OCREngine:
    """Production-ready OCR engine using PaddleOCR."""

    def __init__(self, lang: str = "en", use_gpu: bool = False):
        self.lang = lang
        self.use_gpu = use_gpu
        self._model = None
        logger.info("OCREngine initialized (stub mode)")

    def load_model(self) -> None:
        """Lazy load PaddleOCR model."""
        if self._model is not None:
            return
        try:
            from paddleocr import PaddleOCR
            self._model = PaddleOCR(
                use_angle_cls=True,
                lang=self.lang,
                use_gpu=self.use_gpu,
                show_log=False,
            )
            logger.info("PaddleOCR model loaded")
        except Exception as e:
            logger.error(f"Failed to load PaddleOCR: {e}")
            self._model = None

    def extract_text(self, image_path: Path) -> Dict[str, Any]:
        """
        Extract text from image.
        Returns structured dict with text, confidence, blocks.
        """
        if self._model is None:
            self.load_model()

        result: Dict[str, Any] = {
            "text": "",
            "confidence": 0.0,
            "blocks": [],
            "raw": [],
            "success": False,
        }

        if self._model is None:
            # Fallback stub
            result["text"] = "[OCR not available - stub]"
            result["success"] = False
            return result

        try:
            ocr_result = self._model.ocr(str(image_path), cls=True)
            if ocr_result and ocr_result[0]:
                lines = []
                confidences = []
                blocks = []
                for line in ocr_result[0]:
                    if line and len(line) > 1:
                        bbox = line[0]
                        text_info = line[1]
                        if isinstance(text_info, (list, tuple)) and len(text_info) >= 2:
                            txt, conf = text_info[0], text_info[1]
                            lines.append(txt)
                            confidences.append(float(conf))
                            blocks.append({
                                "text": txt,
                                "confidence": float(conf),
                                "bbox": bbox,
                            })
                full_text = " ".join(lines)
                avg_conf = sum(confidences) / len(confidences) if confidences else 0.0

                result.update({
                    "text": full_text,
                    "confidence": round(avg_conf, 3),
                    "blocks": blocks,
                    "raw": ocr_result,
                    "success": True,
                })
            logger.debug(f"OCR extracted from {image_path.name}: {result['text'][:80]}...")
        except Exception as e:
            logger.error(f"OCR failed on {image_path}: {e}")
            result["text"] = f"[OCR ERROR: {str(e)[:100]}]"

        return result
