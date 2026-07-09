#!/usr/bin/env python3
"""
AI eBay Listing Generator - Launcher
Run with: python run.py
"""

import sys
from pathlib import Path

# Ensure project root is in path
project_root = Path(__file__).resolve().parent
sys.path.insert(0, str(project_root))

from app.gui.main_window import MainWindow
from app.utils.logger import setup_logging

if __name__ == "__main__":
    # Ensure basic directories exist
    (project_root / "logs").mkdir(exist_ok=True)
    (project_root / "photos").mkdir(exist_ok=True)
    (project_root / "exports").mkdir(exist_ok=True)
    (project_root / "processed").mkdir(exist_ok=True)

    print("Starting AI eBay Listing Generator...")
    app = MainWindow()
    app.run()
