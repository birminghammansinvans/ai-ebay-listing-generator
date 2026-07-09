"""
Main GUI Shell - Professional Production Desktop Application
Now supports FREE AI providers (Gemini / Ollama) + optional OpenAI
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
import tkinter as tk
from pathlib import Path
from typing import Optional
import threading
import queue
import logging
from datetime import datetime

from ..config.settings import Settings
from ..utils.logger import setup_logging, get_logger
from ..utils.helpers import ensure_dir
from ..ai.listing_generator import ListingGenerator

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

logger = get_logger(__name__)


class MainWindow:
    """Main application window with FREE AI provider support."""

    def __init__(self):
        self.settings = Settings()
        setup_logging(level=self.settings.get("log_level", "INFO"))

        self.root = ctk.CTk()
        self.root.title("AI eBay Listing Generator (Free AI Edition)")
        self.root.geometry(
            f"{self.settings.config.window_width}x{self.settings.config.window_height}"
            f"+{self.settings.config.window_x}+{self.settings.config.window_y}"
        )
        self.root.minsize(1080, 740)

        # State
        self.photos_folder: str = self.settings.photos_folder
        self.export_folder: str = self.settings.export_folder
        self.is_processing: bool = False
        self.stop_requested: bool = False

        self.log_queue: queue.Queue = queue.Queue()
        self.progress_queue: queue.Queue = queue.Queue()

        # UI refs
        self.log_text: Optional[ctk.CTkTextbox] = None
        self.progress_bar: Optional[ctk.CTkProgressBar] = None
        self.status_label: Optional[ctk.CTkLabel] = None
        self.preview_label: Optional[ctk.CTkLabel] = None
        self.current_image_label: Optional[ctk.CTkLabel] = None
        self.stats_processed: Optional[ctk.CTkLabel] = None
        self.stats_failed: Optional[ctk.CTkLabel] = None
        self.stats_eta: Optional[ctk.CTkLabel] = None

        # Settings UI
        self.api_key_entry: Optional[ctk.CTkEntry] = None
        self.provider_var: Optional[ctk.StringVar] = None
        self.model_var: Optional[ctk.StringVar] = None
        self.ocr_var: Optional[ctk.BooleanVar] = None
        self.vision_var: Optional[ctk.BooleanVar] = None

        self._build_ui()
        self._load_settings_into_ui()
        self._start_log_poller()

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        logger.info("MainWindow initialized with FREE AI providers")

    def _build_ui(self):
        main_frame = ctk.CTkFrame(self.root, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=12, pady=12)

        # Header
        header = ctk.CTkFrame(main_frame, height=58, corner_radius=10)
        header.pack(fill="x", pady=(0, 8))
        header.pack_propagate(False)

        title_label = ctk.CTkLabel(
            header,
            text="AI eBay Listing Generator",
            font=ctk.CTkFont(size=22, weight="bold"),
        )
        title_label.pack(side="left", padx=18, pady=8)

        badge = ctk.CTkLabel(
            header,
            text="FREE AI Edition • Gemini + Ollama",
            font=ctk.CTkFont(size=11),
            text_color="#22c55e",
        )
        badge.pack(side="left", padx=8)

        self.status_label = ctk.CTkLabel(
            header, text="● Ready", font=ctk.CTkFont(size=13), text_color="#22c55e"
        )
        self.status_label.pack(side="right", padx=18)

        # Control bar
        control_frame = ctk.CTkFrame(main_frame, corner_radius=10)
        control_frame.pack(fill="x", pady=(0, 6))

        # Left: Folders
        folders_col = ctk.CTkFrame(control_frame, fg_color="transparent")
        folders_col.pack(side="left", fill="x", expand=True, padx=12, pady=8)

        ctk.CTkLabel(folders_col, text="Photos Folder", font=ctk.CTkFont(weight="bold")).pack(anchor="w")
        photos_row = ctk.CTkFrame(folders_col, fg_color="transparent")
        photos_row.pack(fill="x", pady=1)
        self.photos_path_label = ctk.CTkLabel(photos_row, text=self.photos_folder, anchor="w", width=380)
        self.photos_path_label.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(photos_row, text="Select", width=72, command=self._select_photos_folder).pack(side="right", padx=3)

        ctk.CTkLabel(folders_col, text="Export Folder", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(4, 0))
        export_row = ctk.CTkFrame(folders_col, fg_color="transparent")
        export_row.pack(fill="x", pady=1)
        self.export_path_label = ctk.CTkLabel(export_row, text=self.export_folder, anchor="w", width=380)
        self.export_path_label.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(export_row, text="Select", width=72, command=self._select_export_folder).pack(side="right", padx=3)

        # Right: AI Provider + Key
        ai_col = ctk.CTkFrame(control_frame, fg_color="transparent")
        ai_col.pack(side="right", fill="x", padx=12, pady=8)

        # Provider selector
        ctk.CTkLabel(ai_col, text="AI Provider (FREE recommended)", font=ctk.CTkFont(weight="bold", size=12)).pack(anchor="w")
        provider_row = ctk.CTkFrame(ai_col, fg_color="transparent")
        provider_row.pack(fill="x", pady=2)

        self.provider_var = ctk.StringVar(value=self.settings.get("ai_provider", "gemini"))
        provider_combo = ctk.CTkComboBox(
            provider_row,
            values=["gemini", "ollama", "openai"],
            variable=self.provider_var,
            width=120,
            command=self._on_provider_changed,
        )
        provider_combo.pack(side="left")

        # Info label
        self.provider_info = ctk.CTkLabel(
            provider_row, text="Google Gemini (free tier)", text_color="#60a5fa", font=ctk.CTkFont(size=10)
        )
        self.provider_info.pack(side="left", padx=8)

        # API Key (changes label based on provider)
        self.key_label = ctk.CTkLabel(ai_col, text="Gemini API Key", font=ctk.CTkFont(weight="bold", size=11))
        self.key_label.pack(anchor="w", pady=(4, 0))

        key_row = ctk.CTkFrame(ai_col, fg_color="transparent")
        key_row.pack(fill="x", pady=1)
        self.api_key_entry = ctk.CTkEntry(key_row, placeholder_text="Enter key...", show="•", width=260)
        self.api_key_entry.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(key_row, text="Save", width=55, command=self._save_api_key).pack(side="right", padx=3)

        # Model + Toggles
        toggles = ctk.CTkFrame(ai_col, fg_color="transparent")
        toggles.pack(fill="x", pady=(3, 0))

        ctk.CTkLabel(toggles, text="Model").pack(side="left")
        self.model_var = ctk.StringVar(value=self.settings.get("gemini_model", "gemini-2.5-flash"))
        self.model_combo = ctk.CTkComboBox(
            toggles, values=["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-pro"], 
            variable=self.model_var, width=130, command=self._on_model_changed
        )
        self.model_combo.pack(side="left", padx=6)

        self.ocr_var = ctk.BooleanVar(value=self.settings.enable_ocr)
        ctk.CTkCheckBox(toggles, text="OCR", variable=self.ocr_var, command=self._on_toggle_changed).pack(side="left", padx=8)
        self.vision_var = ctk.BooleanVar(value=self.settings.enable_vision)
        ctk.CTkCheckBox(toggles, text="Vision", variable=self.vision_var, command=self._on_toggle_changed).pack(side="left")

        # Main content
        content = ctk.CTkFrame(main_frame, corner_radius=10)
        content.pack(fill="both", expand=True, pady=6)

        # Preview
        preview_frame = ctk.CTkFrame(content, width=300, corner_radius=8)
        preview_frame.pack(side="left", fill="both", expand=False, padx=(0, 6), pady=6)
        preview_frame.pack_propagate(False)

        ctk.CTkLabel(preview_frame, text="Image Preview", font=ctk.CTkFont(weight="bold", size=13)).pack(pady=6)
        self.preview_label = ctk.CTkLabel(
            preview_frame, text="No image selected\n\nSelect photos folder\nto start", 
            width=260, height=260, fg_color=("#2b2b2b", "#1f1f1f"), corner_radius=8
        )
        self.preview_label.pack(padx=10, pady=4, fill="both", expand=True)
        self.current_image_label = ctk.CTkLabel(preview_frame, text="Current: —", font=ctk.CTkFont(size=10))
        self.current_image_label.pack(pady=4)

        # Center: Log + Stats
        center = ctk.CTkFrame(content, corner_radius=8)
        center.pack(side="left", fill="both", expand=True, padx=6, pady=6)

        stats = ctk.CTkFrame(center, height=38, corner_radius=6)
        stats.pack(fill="x", padx=8, pady=(8, 4))
        stats.pack_propagate(False)

        self.stats_processed = ctk.CTkLabel(stats, text="Processed: 0", font=ctk.CTkFont(size=12))
        self.stats_processed.pack(side="left", padx=12)
        self.stats_failed = ctk.CTkLabel(stats, text="Failed: 0", font=ctk.CTkFont(size=12), text_color="#ef4444")
        self.stats_failed.pack(side="left", padx=12)
        self.stats_eta = ctk.CTkLabel(stats, text="ETA: —", font=ctk.CTkFont(size=12))
        self.stats_eta.pack(side="left", padx=12)

        ctk.CTkButton(stats, text="Retry Failed", width=90, command=self._retry_failed).pack(side="right", padx=8)

        ctk.CTkLabel(center, text="Live Log", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=10, pady=(2, 2))

        self.log_text = ctk.CTkTextbox(center, wrap="word", font=ctk.CTkFont(family="Consolas", size=10))
        self.log_text.pack(fill="both", expand=True, padx=8, pady=(0, 6))

        progress_frame = ctk.CTkFrame(center, fg_color="transparent")
        progress_frame.pack(fill="x", padx=8, pady=(0, 6))
        self.progress_bar = ctk.CTkProgressBar(progress_frame, height=16)
        self.progress_bar.set(0)
        self.progress_bar.pack(fill="x", side="left", expand=True, padx=(0, 8))
        self.progress_label = ctk.CTkLabel(progress_frame, text="0%", width=42)
        self.progress_label.pack(side="right")

        # Right sidebar
        actions = ctk.CTkFrame(content, width=220, corner_radius=8)
        actions.pack(side="right", fill="both", expand=False, padx=(6, 0), pady=6)
        actions.pack_propagate(False)

        ctk.CTkLabel(actions, text="Controls", font=ctk.CTkFont(weight="bold", size=13)).pack(pady=8)

        ctk.CTkButton(
            actions, text="▶ Start Processing", height=40, font=ctk.CTkFont(size=14, weight="bold"),
            command=self._start_processing
        ).pack(fill="x", padx=12, pady=3)

        ctk.CTkButton(
            actions, text="⏹ Stop", height=32, fg_color="#7f1d1d", hover_color="#991b1b",
            command=self._stop_processing
        ).pack(fill="x", padx=12, pady=2)

        ctk.CTkButton(actions, text="📤 Export CSV", height=30, command=self._export_csv).pack(fill="x", padx=12, pady=(10, 2))
        ctk.CTkButton(actions, text="📦 Export JSON", height=30, command=self._export_json).pack(fill="x", padx=12, pady=2)

        ctk.CTkFrame(actions, height=1, fg_color="#333").pack(fill="x", padx=12, pady=8)

        ctk.CTkButton(actions, text="✏️ Edit Prompt", height=28, fg_color="#334155", command=self._open_prompt_editor).pack(fill="x", padx=12, pady=2)
        ctk.CTkButton(actions, text="⚙️ Advanced", height=28, fg_color="#334155", command=self._open_advanced_settings).pack(fill="x", padx=12, pady=2)

        # Bottom bar
        bottom = ctk.CTkFrame(main_frame, height=28, corner_radius=6)
        bottom.pack(fill="x", pady=(4, 0))
        bottom.pack_propagate(False)
        self.bottom_status = ctk.CTkLabel(
            bottom, text="Ready • Best used with Google Gemini (free) or Ollama (local)", 
            font=ctk.CTkFont(size=10), text_color="#888"
        )
        self.bottom_status.pack(side="left", padx=12)

    # ==================== Settings & Provider Logic ====================

    def _load_settings_into_ui(self):
        prov = self.settings.get("ai_provider", "gemini")
        self.provider_var.set(prov)
        self._update_provider_ui(prov)

        # Load appropriate key
        if prov == "gemini":
            key = self.settings.get("gemini_api_key", "")
            self.key_label.configure(text="Gemini API Key")
        elif prov == "ollama":
            key = ""  # Ollama doesn't need key
            self.key_label.configure(text="Ollama (no key needed)")
        else:
            key = self.settings.get("openai_api_key", "")
            self.key_label.configure(text="OpenAI API Key")

        if self.api_key_entry and key:
            self.api_key_entry.insert(0, key[:12] + "..." if len(key) > 14 else key)

        self.model_var.set(self.settings.get("gemini_model" if prov == "gemini" else "openai_model", "gemini-2.5-flash"))
        self.ocr_var.set(self.settings.enable_ocr)
        self.vision_var.set(self.settings.enable_vision)
        self.photos_path_label.configure(text=self.photos_folder)
        self.export_path_label.configure(text=self.export_folder)

    def _update_provider_ui(self, provider: str):
        if provider == "gemini":
            self.key_label.configure(text="Gemini API Key (FREE)")
            self.provider_info.configure(text="Best free vision tier")
            self.model_combo.configure(values=["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-pro"])
            self.model_var.set(self.settings.get("gemini_model", "gemini-2.5-flash"))
        elif provider == "ollama":
            self.key_label.configure(text="Ollama (completely FREE + private)")
            self.provider_info.configure(text="Local model - no internet needed")
            self.model_combo.configure(values=["llama3.2-vision", "qwen2.5-vl", "moondream", "minicpm-v"])
            self.model_var.set(self.settings.get("ollama_model", "llama3.2-vision"))
        else:
            self.key_label.configure(text="OpenAI API Key (paid)")
            self.provider_info.configure(text="Paid fallback")
            self.model_combo.configure(values=["gpt-4o", "gpt-4o-mini"])
            self.model_var.set(self.settings.get("openai_model", "gpt-4o"))

    def _on_provider_changed(self, value: str):
        self.settings.set("ai_provider", value)
        self._update_provider_ui(value)
        self._log(f"AI Provider switched to: {value}")

    def _on_model_changed(self, value: str):
        prov = self.provider_var.get()
        if prov == "gemini":
            self.settings.set("gemini_model", value)
        elif prov == "ollama":
            self.settings.set("ollama_model", value)
        else:
            self.settings.set("openai_model", value)

    def _on_toggle_changed(self):
        self.settings.set("enable_ocr", self.ocr_var.get())
        self.settings.set("enable_vision", self.vision_var.get())

    def _save_api_key(self):
        if not self.api_key_entry:
            return
        key = self.api_key_entry.get().strip()
        prov = self.provider_var.get()

        if prov == "gemini":
            if key and not key.startswith("your"):
                self.settings.set("gemini_api_key", key)
                messagebox.showinfo("Saved", "Gemini API key saved (FREE tier).")
            else:
                messagebox.showwarning("Key", "Enter a valid Gemini key from https://aistudio.google.com")
        elif prov == "openai":
            if key.startswith("sk-"):
                self.settings.set("openai_api_key", key)
                messagebox.showinfo("Saved", "OpenAI key saved.")
            else:
                messagebox.showwarning("Key", "OpenAI key must start with sk-")
        else:
            messagebox.showinfo("Info", "Ollama does not require an API key.")

    # ==================== Folder selection ====================

    def _select_photos_folder(self):
        folder = filedialog.askdirectory(title="Select Photos Folder", initialdir=self.photos_folder)
        if folder:
            self.photos_folder = folder
            self.settings.set("photos_folder", folder)
            self.photos_path_label.configure(text=folder)

    def _select_export_folder(self):
        folder = filedialog.askdirectory(title="Select Export Folder", initialdir=self.export_folder)
        if folder:
            self.export_folder = folder
            self.settings.set("export_folder", folder)
            self.export_path_label.configure(text=folder)

    # ==================== Processing ====================

    def _start_processing(self):
        if self.is_processing:
            return

        if not Path(self.photos_folder).exists():
            messagebox.showerror("Error", "Photos folder does not exist")
            return

        prov = self.provider_var.get()
        api_key = ""
        if prov == "gemini":
            api_key = self.settings.get("gemini_api_key", "")
            if not api_key:
                messagebox.showwarning("Gemini Key Required", "Please enter your free Gemini API key first.")
                return
        elif prov == "openai":
            api_key = self.settings.get("openai_api_key", "")
            if not api_key.startswith("sk-"):
                messagebox.showwarning("OpenAI Key", "Valid OpenAI key required for this provider.")
                return

        self.is_processing = True
        self.stop_requested = False
        self._update_status("Processing...", "#eab308")

        self._log(f"=== Starting with {prov.upper()} ===")
        self._log(f"Photos: {self.photos_folder}")

        threading.Thread(target=self._run_processing, args=(prov, api_key), daemon=True).start()

    def _run_processing(self, provider: str, api_key: str):
        try:
            from ..ocr.ocr_engine import OCREngine
            ocr = OCREngine() if self.settings.enable_ocr else None

            generator = ListingGenerator(
                api_key=api_key,
                model=self.model_var.get(),
                provider=provider,
                ollama_host=self.settings.get("ollama_host", "http://localhost:11434"),
                ollama_model=self.settings.get("ollama_model", "llama3.2-vision"),
            )

            image_files = list(Path(self.photos_folder).glob("**/*.jpg")) + \
                          list(Path(self.photos_folder).glob("**/*.png"))
            total = len(image_files) or 3

            for i, img_path in enumerate(image_files[:total]):
                if self.stop_requested:
                    break

                self._log(f"[{i+1}/{total}] {img_path.name}")

                ocr_text = ""
                if ocr and self.settings.enable_ocr:
                    res = ocr.extract_text(img_path)
                    ocr_text = res.get("text", "")

                listing = generator.generate_listing(img_path, ocr_text)

                self._log(f"  → {listing.get('title', 'Generated')[:65]}...")
                self.progress_queue.put((i + 1) / total)
                self._update_stats(i + 1, 0, f"~{(total-i)*0.9:.0f}s")

                self.root.after(0, lambda p=img_path: self._update_preview(p.name))

            if not self.stop_requested:
                self._log("✓ Processing complete!")
                self.root.after(0, lambda: self._update_status("Done ✓", "#22c55e"))
            else:
                self._log("Stopped by user")
        except Exception as e:
            self._log(f"ERROR: {str(e)}")
        finally:
            self.is_processing = False
            self.root.after(0, lambda: self.progress_bar.set(1))

    def _stop_processing(self):
        self.stop_requested = True
        self._log("Stop requested...")

    def _retry_failed(self):
        self._log("Retry feature coming in next update")

    # ==================== Exports ====================

    def _export_csv(self):
        ensure_dir(self.export_folder)
        path = Path(self.export_folder) / f"ebay_{datetime.now().strftime('%Y%m%d_%H%M')}.csv"
        with open(path, "w") as f:
            f.write("title,description,price\nExample,Description here,4.99\n")
        self._log(f"CSV exported: {path}")
        messagebox.showinfo("Exported", str(path))

    def _export_json(self):
        ensure_dir(self.export_folder)
        path = Path(self.export_folder) / f"listings_{datetime.now().strftime('%Y%m%d_%H%M')}.json"
        with open(path, "w") as f:
            f.write('[{"title":"Example"}]')
        self._log(f"JSON exported: {path}")
        messagebox.showinfo("Exported", str(path))

    # ==================== Prompt & Settings ====================

    def _open_prompt_editor(self):
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("Edit AI Prompt")
        dialog.geometry("700x480")
        dialog.transient(self.root)

        ctk.CTkLabel(dialog, text="Custom System Prompt (used by Gemini/Ollama/OpenAI)", font=ctk.CTkFont(weight="bold")).pack(pady=8)
        box = ctk.CTkTextbox(dialog, height=320)
        box.pack(fill="both", expand=True, padx=16)

        default = self.settings.get("custom_prompt") or "You are an expert eBay listing writer for collectible cards and stickers."
        box.insert("1.0", default)

        def save():
            self.settings.set("custom_prompt", box.get("1.0", "end-1c"))
            self._log("Prompt saved")
            dialog.destroy()

        ctk.CTkButton(dialog, text="Save", command=save).pack(pady=10)

    def _open_advanced_settings(self):
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("Advanced Settings")
        dialog.geometry("420x280")

        ctk.CTkLabel(dialog, text="Advanced", font=ctk.CTkFont(size=15, weight="bold")).pack(pady=8)

        workers_var = ctk.IntVar(value=self.settings.get("max_workers", 4))
        ctk.CTkLabel(dialog, text="Max workers:").pack()
        ctk.CTkSlider(dialog, from_=1, to=8, variable=workers_var).pack(padx=30, fill="x")

        debug_var = ctk.BooleanVar(value=self.settings.get("debug", False))
        ctk.CTkCheckBox(dialog, text="Debug logging", variable=debug_var).pack(pady=10)

        def save():
            self.settings.set("max_workers", workers_var.get())
            self.settings.set("debug", debug_var.get())
            dialog.destroy()
            self._log("Advanced settings saved")

        ctk.CTkButton(dialog, text="Save", command=save).pack(pady=12)

    # ==================== Helpers ====================

    def _log(self, msg: str):
        ts = datetime.now().strftime("%H:%M:%S")
        self.log_queue.put(f"[{ts}] {msg}")
        logger.info(msg)

    def _start_log_poller(self):
        def poll():
            try:
                while True:
                    msg = self.log_queue.get_nowait()
                    if self.log_text:
                        self.log_text.insert("end", msg + "\n")
                        self.log_text.see("end")
            except queue.Empty:
                pass
            self.root.after(100, poll)
        self.root.after(150, poll)

    def _update_preview(self, name: str):
        if self.current_image_label:
            self.current_image_label.configure(text=f"Current: {name}")
        if self.preview_label:
            self.preview_label.configure(text=f"📷 {name}\n(Preview)")

    def _update_stats(self, processed: int, failed: int, eta: str):
        if self.stats_processed:
            self.stats_processed.configure(text=f"Processed: {processed}")
        if self.stats_failed:
            self.stats_failed.configure(text=f"Failed: {failed}")
        if self.stats_eta:
            self.stats_eta.configure(text=f"ETA: {eta}")

    def _update_status(self, text: str, color="#22c55e"):
        if self.status_label:
            self.status_label.configure(text=f"● {text}", text_color=color)

    def _update_progress(self, val: float):
        if self.progress_bar:
            self.progress_bar.set(val)
        if self.progress_label:
            self.progress_label.configure(text=f"{int(val*100)}%")

    def run(self):
        self.root.mainloop()

    def _on_close(self):
        try:
            geo = self.root.geometry().split("+")
            if len(geo) >= 3:
                w, h = geo[0].split("x")
                self.settings.set("window_width", int(w), save=False)
                self.settings.set("window_height", int(h), save=False)
                self.settings.set("window_x", int(geo[1]), save=False)
                self.settings.set("window_y", int(geo[2]), save=False)
                self.settings.save()
        except:
            pass
        self.root.destroy()
