"""Tkinter GUI for Collectong Bot - multi-product tab support."""

import threading
import time
import tkinter as tk
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText

import requests

from config import load_config, extract_handle, DEFAULT_CONFIG, CONFIG_PATH
from monitor import fetch_product, check_availability
from checkout import build_checkout_url, open_checkout, alert_sound, notify


class MonitorTab:
    """Per-product monitoring tab with its own log, controls, and worker thread."""

    def __init__(self, notebook: ttk.Notebook, parent_gui: "CollectongGUI",
                 tab_number: int, initial_url: str = ""):
        self.notebook = notebook
        self.parent = parent_gui
        self.root = parent_gui.root

        self.stop_event = threading.Event()
        self.worker_thread = None
        self.session = requests.Session()

        self.frame = ttk.Frame(notebook, padding=5)
        notebook.add(self.frame, text=f"Product {tab_number}")
        self.tab_number = tab_number

        self._build_tab_ui(initial_url)
        self._set_status("Idle")

    def _build_tab_ui(self, initial_url: str):
        # -- URL + buttons row --
        url_frame = ttk.Frame(self.frame)
        url_frame.pack(fill="x", pady=(0, 5))

        ttk.Label(url_frame, text="URL:").pack(side="left")
        self.url_var = tk.StringVar(value=initial_url)
        self.url_entry = ttk.Entry(url_frame, textvariable=self.url_var, width=52)
        self.url_entry.pack(side="left", fill="x", expand=True, padx=(5, 5))

        self.start_btn = ttk.Button(url_frame, text="Start", width=7, command=self._start)
        self.start_btn.pack(side="left", padx=(0, 3))

        self.stop_btn = ttk.Button(url_frame, text="Stop", width=7,
                                   command=self._stop, state="disabled")
        self.stop_btn.pack(side="left")

        # -- Log area --
        log_frame = ttk.LabelFrame(self.frame, text="Log", padding=5)
        log_frame.pack(fill="both", expand=True, pady=(0, 5))

        self.log = ScrolledText(log_frame, height=12, width=70,
                                state="disabled", font=("Consolas", 9))
        self.log.pack(fill="both", expand=True)

        # -- Status bar --
        self.status_var = tk.StringVar()
        ttk.Label(self.frame, textvariable=self.status_var,
                  relief="sunken", anchor="w", padding=(5, 2)).pack(fill="x")

    # -- Helpers --

    def _log(self, msg: str):
        timestamp = time.strftime("%H:%M:%S")
        line = f"[{timestamp}] {msg}\n"
        self.root.after(0, self._append_log, line)

    def _append_log(self, line: str):
        self.log.configure(state="normal")
        self.log.insert("end", line)
        self.log.see("end")
        self.log.configure(state="disabled")

    def _set_status(self, text: str):
        self.root.after(0, self.status_var.set, f"Status: {text}")

    def _set_tab_title(self, title: str):
        try:
            idx = self.notebook.index(self.frame)
            self.notebook.tab(idx, text=title)
        except tk.TclError:
            pass

    # -- Start / Stop --

    def _start(self):
        url = self.url_var.get().strip()
        if not url:
            self._log("ERROR: Product URL is required.")
            return

        try:
            handle = extract_handle(url)
        except ValueError as e:
            self._log(f"ERROR: {e}")
            return

        interval_ms = self.parent.interval_var.get()
        if interval_ms < 100:
            self._log("ERROR: Poll interval must be at least 100 ms.")
            return

        self.stop_event.clear()
        self.session = requests.Session()

        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.url_entry.configure(state="disabled")
        self._set_status("Monitoring")
        self._set_tab_title(handle)
        self._log(f"Started - polling '{handle}' every {interval_ms}ms")

        qty = self.parent.qty_var.get()
        timeout = self.parent.timeout_var.get()

        self.worker_thread = threading.Thread(
            target=self._poll_worker,
            args=(handle, interval_ms / 1000.0, qty, timeout),
            daemon=True,
        )
        self.worker_thread.start()

    def _stop(self):
        self.stop_event.set()
        self.start_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        self.url_entry.configure(state="normal")
        self._set_status("Stopped")
        self._log("Stopped by user.")

    def stop_if_running(self):
        """Stop the worker thread if it is currently running."""
        if self.worker_thread and self.worker_thread.is_alive():
            self.stop_event.set()

    # -- Worker thread --

    def _poll_worker(self, handle: str, interval_s: float,
                     quantity: int, timeout: float):
        poll_count = 0

        while not self.stop_event.is_set():
            poll_count += 1
            try:
                product = fetch_product(self.session, handle, timeout=timeout)
                available = check_availability(product)
            except Exception as e:
                self._log(f"Poll #{poll_count} - error: {e}")
                if self.stop_event.wait(interval_s):
                    return
                continue

            if available:
                self._on_available(product, available, quantity)
                return

            self._log(f"Poll #{poll_count} - not available yet")

            if self.stop_event.wait(interval_s):
                return

    def _on_available(self, product: dict, variants: list[dict], quantity: int):
        product_title = product.get("title", "Unknown")
        variant = variants[0]

        self._set_status("Available!")
        self._log(f"AVAILABLE! {product_title} - {variant['title']} - ${variant['price']}")

        if self.parent.sound_var.get():
            alert_sound()

        notify(product_title, variant["title"], variant["price"])

        if self.parent.browser_var.get():
            url = open_checkout(variant["id"], quantity)
            self._log(f"Browser opened -> {url}")
        else:
            url = build_checkout_url(variant["id"], quantity)
            self._log(f"Checkout URL: {url}")

        self._log("Complete checkout manually in your browser. Good luck!")

        self.root.after(0, lambda: self.start_btn.configure(state="normal"))
        self.root.after(0, lambda: self.stop_btn.configure(state="disabled"))
        self.root.after(0, lambda: self.url_entry.configure(state="normal"))


class CollectongGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Collectong Bot")
        self.root.resizable(True, True)

        self.tabs: list[MonitorTab] = []

        self._load_initial_config()
        self._build_ui()

    # -- Config --

    def _load_initial_config(self):
        try:
            cfg = load_config()
        except Exception:
            cfg = dict(DEFAULT_CONFIG)
        self.initial_config = cfg

    # -- UI --

    def _build_ui(self):
        cfg = self.initial_config

        # -- Shared settings frame --
        settings = ttk.LabelFrame(self.root, text="Settings", padding=10)
        settings.pack(fill="x", padx=10, pady=(10, 5))

        ttk.Label(settings, text="Poll interval (ms):").grid(
            row=0, column=0, sticky="w")
        self.interval_var = tk.IntVar(value=cfg.get("poll_interval_ms", 500))
        ttk.Spinbox(settings, textvariable=self.interval_var,
                    from_=100, to=60000, width=8).grid(
            row=0, column=1, sticky="w", padx=(5, 0))

        ttk.Label(settings, text="Quantity:").grid(
            row=0, column=2, sticky="w", padx=(15, 0))
        self.qty_var = tk.IntVar(value=cfg.get("quantity", 1))
        ttk.Spinbox(settings, textvariable=self.qty_var,
                    from_=1, to=99, width=5).grid(
            row=0, column=3, sticky="w", padx=(5, 0))

        ttk.Label(settings, text="Timeout (min):").grid(
            row=1, column=0, sticky="w", pady=(5, 0))
        self.timeout_var = tk.DoubleVar(value=cfg.get("timeout_s", 3.0))
        ttk.Spinbox(settings, textvariable=self.timeout_var,
                    from_=1, to=30, increment=0.5, width=8).grid(
            row=1, column=1, sticky="w", padx=(5, 0), pady=(5, 0))

        self.browser_var = tk.BooleanVar(value=cfg.get("open_browser", True))
        ttk.Checkbutton(settings, text="Open browser on availability",
                        variable=self.browser_var).grid(
            row=2, column=0, columnspan=2, sticky="w", pady=(5, 0))

        self.sound_var = tk.BooleanVar(value=cfg.get("sound_alert", True))
        ttk.Checkbutton(settings, text="Sound alert",
                        variable=self.sound_var).grid(
            row=2, column=2, columnspan=2, sticky="w", pady=(5, 0))

        settings.columnconfigure(1, weight=1)

        # -- Tab management buttons --
        tab_btn_frame = ttk.Frame(self.root)
        tab_btn_frame.pack(fill="x", padx=10, pady=(5, 0))

        ttk.Button(tab_btn_frame, text="+ Add Tab",
                   command=self._add_tab).pack(side="left", padx=(0, 5))
        ttk.Button(tab_btn_frame, text="- Remove Tab",
                   command=self._remove_tab).pack(side="left")

        # -- Notebook --
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=(5, 10))

        # First tab pre-populated from config
        self._add_tab(initial_url=cfg.get("product_url", ""))

    # -- Tab management --

    def _next_tab_number(self) -> int:
        used = {tab.tab_number for tab in self.tabs}
        n = 1
        while n in used:
            n += 1
        return n

    def _add_tab(self, initial_url: str = ""):
        tab = MonitorTab(self.notebook, self, self._next_tab_number(), initial_url)
        self.tabs.append(tab)
        self.notebook.select(tab.frame)

    def _remove_tab(self):
        if len(self.tabs) <= 1:
            return

        idx = self.notebook.index(self.notebook.select())
        tab = self.tabs[idx]
        tab.stop_if_running()
        self.notebook.forget(tab.frame)
        tab.frame.destroy()
        self.tabs.pop(idx)


def main():
    root = tk.Tk()
    CollectongGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
