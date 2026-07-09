"""
Production Configuration System
- Loads from .env
- Persists user settings to config/settings.json
- Provides typed access to all config values
- Auto-saves on changes
"""

import os
import json
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import Optional, Dict, Any, List
from dotenv import load_dotenv
import logging

logger = logging.getLogger(__name__)

# Project root: two levels up from app/config/
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG_DIR = PROJECT_ROOT / "app" / "config"
DEFAULT_CONFIG_FILE = DEFAULT_CONFIG_DIR / "settings.json"


@dataclass
class AppConfig:
    """Typed application configuration dataclass."""
    # AI Provider Selection (FREE first!)
    ai_provider: str = "gemini"   # "gemini" (free best), "ollama" (free local), "openai" (paid)

    # Gemini (Google AI Studio) - BEST FREE TIER (vision + text)
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"

    # Ollama (100% free + private)
    ollama_model: str = "llama3.2-vision"
    ollama_host: str = "http://localhost:11434"

    # OpenAI (optional paid fallback only)
    openai_api_key: str = ""
    openai_model: str = "gpt-4o"
    openai_timeout: int = 120
    openai_max_retries: int = 3

    # Processing toggles
    enable_ocr: bool = True
    enable_vision: bool = True

    # Paths
    photos_folder: str = str(PROJECT_ROOT / "photos")
    export_folder: str = str(PROJECT_ROOT / "exports")
    processed_folder: str = str(PROJECT_ROOT / "processed")

    # UI Settings
    theme: str = "dark"  # "dark" or "light"
    window_width: int = 1280
    window_height: int = 800
    window_x: int = 100
    window_y: int = 100

    # Processing
    max_workers: int = 4
    batch_size: int = 10

    # Prompting
    prompt_profile: str = "default"
    custom_prompt: str = ""

    # Advanced
    debug: bool = False
    log_level: str = "INFO"

    # History
    last_used_folders: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AppConfig":
        """Create instance from dictionary."""
        # Filter out unknown keys for forward compatibility
        known_fields = {f.name for f in cls.__dataclass_fields__.values()}
        filtered = {k: v for k, v in data.items() if k in known_fields}
        return cls(**filtered)


class Settings:
    """
    Central configuration manager.
    Thread-safe singleton pattern (simple implementation).
    Loads .env + persistent settings.json
    """

    _instance: Optional["Settings"] = None
    _initialized: bool = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        self.config_dir = DEFAULT_CONFIG_DIR
        self.config_file = DEFAULT_CONFIG_FILE
        self.config_dir.mkdir(parents=True, exist_ok=True)

        # Load .env first (secrets)
        self._load_env()

        # Load or create persistent settings
        self._config = self._load_or_create_config()

        # Merge .env overrides (secrets take priority)
        self._apply_env_overrides()

        self._initialized = True
        logger.info("Settings initialized successfully")

    def _load_env(self) -> None:
        """Load .env file if present."""
        env_path = PROJECT_ROOT / ".env"
        if env_path.exists():
            load_dotenv(env_path)
            logger.debug(f"Loaded .env from {env_path}")
        else:
            # Try .env.example as fallback (no values)
            env_example = PROJECT_ROOT / ".env.example"
            if env_example.exists():
                load_dotenv(env_example, override=False)

    def _load_or_create_config(self) -> AppConfig:
        """Load existing config or create with defaults."""
        if self.config_file.exists():
            try:
                with open(self.config_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                config = AppConfig.from_dict(data)
                logger.info("Loaded existing settings.json")
                return config
            except Exception as e:
                logger.warning(f"Failed to load settings.json: {e}. Creating defaults.")
        
        # Create default
        config = AppConfig()
        self._save_config(config)
        logger.info("Created default settings.json")
        return config

    def _save_config(self, config: AppConfig) -> None:
        """Persist config to disk."""
        try:
            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump(config.to_dict(), f, indent=2, ensure_ascii=False)
            logger.debug("Settings saved successfully")
        except Exception as e:
            logger.error(f"Failed to save settings: {e}")

    def _apply_env_overrides(self) -> None:
        """Apply environment variable overrides (for secrets and overrides)."""
        env_overrides = {
            "openai_api_key": os.getenv("OPENAI_API_KEY", ""),
            "openai_model": os.getenv("OPENAI_MODEL", self._config.openai_model),
            "openai_timeout": int(os.getenv("OPENAI_TIMEOUT", self._config.openai_timeout)),
            "openai_max_retries": int(os.getenv("OPENAI_MAX_RETRIES", self._config.openai_max_retries)),
            "debug": os.getenv("DEBUG", "false").lower() == "true",
            "max_workers": int(os.getenv("MAX_WORKERS", self._config.max_workers)),
        }

        for key, value in env_overrides.items():
            if value and (key == "openai_api_key" or not getattr(self._config, key, None)):
                setattr(self._config, key, value)

        # Always take API key from env if set
        if os.getenv("OPENAI_API_KEY"):
            self._config.openai_api_key = os.getenv("OPENAI_API_KEY")

    # --------------------
    # Public API
    # --------------------

    @property
    def config(self) -> AppConfig:
        return self._config

    def get(self, key: str, default: Any = None) -> Any:
        """Get a config value."""
        return getattr(self._config, key, default)

    def set(self, key: str, value: Any, save: bool = True) -> None:
        """Set a config value and optionally persist."""
        if hasattr(self._config, key):
            setattr(self._config, key, value)
            if save:
                self._save_config(self._config)
            logger.debug(f"Config updated: {key} = {value}")
        else:
            logger.warning(f"Unknown config key: {key}")

    def update(self, updates: Dict[str, Any], save: bool = True) -> None:
        """Bulk update multiple settings."""
        for key, value in updates.items():
            if hasattr(self._config, key):
                setattr(self._config, key, value)
        if save:
            self._save_config(self._config)
        logger.info(f"Config updated with {len(updates)} values")

    def save(self) -> None:
        """Explicitly save current settings."""
        self._save_config(self._config)

    def reset_to_defaults(self) -> None:
        """Reset to factory defaults (keeps API key if present)."""
        api_key = self._config.openai_api_key
        self._config = AppConfig()
        if api_key:
            self._config.openai_api_key = api_key
        self._save_config(self._config)
        logger.info("Settings reset to defaults")

    # Convenience getters
    @property
    def api_key(self) -> str:
        return self._config.openai_api_key

    @property
    def model(self) -> str:
        return self._config.openai_model

    @property
    def photos_folder(self) -> str:
        return self._config.photos_folder

    @property
    def export_folder(self) -> str:
        return self._config.export_folder

    @property
    def enable_ocr(self) -> bool:
        return self._config.enable_ocr

    @property
    def enable_vision(self) -> bool:
        return self._config.enable_vision

    @property
    def theme(self) -> str:
        return self._config.theme

    def validate(self) -> List[str]:
        """Return list of validation errors (empty = valid)."""
        errors = []
        if not self.api_key or self.api_key.startswith("sk-your"):
            errors.append("OpenAI API Key is missing or invalid")
        if not Path(self.photos_folder).exists():
            errors.append(f"Photos folder does not exist: {self.photos_folder}")
        return errors

    def __repr__(self) -> str:
        return f"Settings(api_key_set={bool(self.api_key)}, model={self.model}, theme={self.theme})"
