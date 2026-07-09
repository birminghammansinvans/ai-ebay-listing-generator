"""
eBay-compatible CSV exporter (shell).
Full implementation coming in next phase.
"""

from pathlib import Path
from typing import List, Dict, Any
import pandas as pd
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class CSVExporter:
    """Generates eBay-ready and archive CSVs + per-item JSON."""

    def __init__(self, export_dir: str | Path):
        self.export_dir = Path(export_dir)
        self.export_dir.mkdir(parents=True, exist_ok=True)

    def export_listings(self, listings: List[Dict[str, Any]], base_name: str = "ebay") -> Dict[str, Path]:
        """Export multiple formats. Returns paths created."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        ebay_csv = self.export_dir / f"{base_name}_listings_{timestamp}.csv"
        archive_csv = self.export_dir / f"{base_name}_archive_{timestamp}.csv"
        json_path = self.export_dir / f"{base_name}_full_{timestamp}.json"

        # Placeholder: create basic CSVs
        if listings:
            df = pd.DataFrame(listings)
        else:
            df = pd.DataFrame(columns=["title", "subtitle", "description", "price", "filename"])

        # eBay format (minimal)
        ebay_df = df[["title", "description"]].copy() if not df.empty else df
        ebay_df.to_csv(ebay_csv, index=False)

        # Archive format (full)
        df.to_csv(archive_csv, index=False)

        # JSON
        import json
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(listings or [], f, indent=2, ensure_ascii=False)

        logger.info(f"Exported: {ebay_csv}, {archive_csv}, {json_path}")
        return {
            "ebay_csv": ebay_csv,
            "archive_csv": archive_csv,
            "json": json_path
        }

    def generate_ebay_template(self) -> Path:
        """Create a blank eBay template CSV."""
        template = self.export_dir / "ebay_template.csv"
        pd.DataFrame(columns=[
            "Title", "Description", "Price", "Quantity", "Condition",
            "Category", "Item Specifics", "Photos"
        ]).to_csv(template, index=False)
        return template
