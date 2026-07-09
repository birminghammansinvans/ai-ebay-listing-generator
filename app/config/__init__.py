"""
Configuration system for AI eBay Listing Generator.

Handles:
- Environment variables (.env)
- Persistent user settings (JSON)
- Default values
- Validation
"""

from .settings import Settings, AppConfig

__all__ = ["Settings", "AppConfig"]
