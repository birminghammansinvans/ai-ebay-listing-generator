"""
Common helper functions.
"""

import os
from pathlib import Path
from typing import List, Optional
import re


def ensure_dir(path: str | Path) -> Path:
    """Create directory if it doesn't exist. Return Path object."""
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def get_image_files(folder: str | Path, recursive: bool = False) -> List[Path]:
    """
    Return list of image files in folder.
    Supported: .jpg, .jpeg, .png, .webp, .tif, .tiff
    """
    folder = Path(folder)
    if not folder.exists():
        return []

    exts = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp"}

    if recursive:
        files = [p for p in folder.rglob("*") if p.suffix.lower() in exts]
    else:
        files = [p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in exts]

    return sorted(files)


def sanitize_filename(name: str, max_length: int = 120) -> str:
    """Remove unsafe characters and limit length."""
    # Remove/replace unsafe chars
    name = re.sub(r'[<>:"/\\|?*\x00-\x1F]', '_', name)
    name = re.sub(r'\s+', ' ', name).strip()
    name = name.strip("._ ")
    if len(name) > max_length:
        name = name[:max_length].rsplit(' ', 1)[0] + "..."
    return name or "untitled"


def get_file_size_mb(path: Path) -> float:
    """Return file size in MB."""
    try:
        return path.stat().st_size / (1024 * 1024)
    except Exception:
        return 0.0


def truncate_text(text: str, max_len: int = 80) -> str:
    """Truncate text for display."""
    if len(text) <= max_len:
        return text
    return text[:max_len - 3] + "..."
