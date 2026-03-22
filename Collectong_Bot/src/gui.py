"""Tkinter GUI for Collectong Bot with sidebar navigation and dashboard."""

import logging
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText
from datetime import datetime, timedelta
import webbrowser

import requests

from .config import load_config, extract_handle, DEFAULT_CONFIG, CONFIG_PATH
from .monitor import fetch_product, check_availability
from .checkout import perform_checkout, build_checkout_url, alert_sound, notify
from .logger import setup_logging, get_logger
from .donation import get_donation_url

logger = get_logger(__name__)


class DashboardFrame:
    """Main dashboard showing checkout progress and active monitors."""

    def __init__(self, parent, parent_gui):
        self.parent = parent
        self.parent_gui = parent_gui
        self.frame = ttk.Frame(parent, padding=10)

        self.current_product = None
        self.current_status = "Idle"
        self.start_time = None
        self.progress_value = 0

        self._build_ui()

    def _build_ui(self):
        # Title
        title = ttk.Label(self.frame, text="Dashboard", font=("Segoe UI", 16, "bold"))
        title.pack(anchor="w", pady=(0, 10))

        # Checkout Progress Section
        progress_frame = ttk.LabelFrame(self.frame, text="Checkout Progress", padding=10)
        progress_frame.pack(fill="x", pady=(0, 10))

        # Product name
        self.product_label = ttk.Label(progress_frame, text="Product: -", font=("Segoe UI", 10))
        self.product_label.pack(anchor="w", pady=(0, 5))

        # Status
        self.status_label = ttk.Label(progress_frame, text="Status: Idle", font=("Segoe UI", 10))
        self.status_label.pack(anchor="w", pady=(0, 5))

        # Elapsed time
        self.time_label = ttk.Label(progress_frame, text="Time: 00:00:00", font=("Segoe UI", 10))
        self.time_label.pack(anchor="w", pady=(0, 10))

        # Progress bar
        self.progress_bar = ttk.Progressbar(progress_frame, mode="determinate", length=400)
        self.progress_bar.pack(fill="x", pady=(0, 5))

        # Progress percentage
        self.progress_label = ttk.Label(progress_frame, text="0%", font=("Segoe UI", 9))
        self.progress_label.pack(anchor="w")

        # Active Monitors Section
        monitors_frame = ttk.LabelFrame(self.frame, text="Active Monitors", padding=10)
        monitors_frame.pack(fill="both", expand=True, pady=(0, 10))

        # Monitors list
        self.monitors_text = ScrolledText(monitors_frame, height=8, width=60, state="disabled", font=("Consolas", 9))
        self.monitors_text.pack(fill="both", expand=True)

        # Recent Activity Section
        activity_frame = ttk.LabelFrame(self.frame, text="Recent Activity", padding=10)
        activity_frame.pack(fill="both", expand=True)

        self.activity_text = ScrolledText(activity_frame, height=10, width=60, state="disabled", font=("Consolas", 9))
        self.activity_text.pack(fill="both", expand=True)

        # Start updating time
        self._update_time()

    def _update_time(self):
        """Update elapsed time display."""
        if self.start_time:
            elapsed = datetime.now() - self.start_time
            hours, remainder = divmod(int(elapsed.total_seconds()), 3600)
            minutes, seconds = divmod(remainder, 60)
            self.time_label.config(text=f"Time: {hours:02d}:{minutes:02d}:{seconds:02d}")

        # Schedule next update
        self.frame.after(1000, self._update_time)

    def update_status(self, product_name: str = None, status: str = None, progress: int = None):
        """Update dashboard status."""
        if product_name:
            self.current_product = product_name
            self.product_label.config(text=f"Product: {product_name}")

        if status:
            self.current_status = status
            self.status_label.config(text=f"Status: {status}")

            # Update progress based on status
            if status == "Monitoring":
                progress = 25
                if not self.start_time:
                    self.start_time = datetime.now()
            elif status == "Available":
                progress = 50
            elif status == "Checking Out":
                progress = 75
            elif status == "Complete" or status == "Error":
                progress = 100
            elif status == "Idle":
                progress = 0
                self.start_time = None

        if progress is not None:
            self.progress_value = progress
            self.progress_bar["value"] = progress
            self.progress_label.config(text=f"{progress}%")

    def add_activity(self, message: str):
        """Add message to recent activity log."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        line = f"[{timestamp}] {message}\n"

        self.activity_text.configure(state="normal")
        self.activity_text.insert("end", line)
        self.activity_text.see("end")
        self.activity_text.configure(state="disabled")

    def update_monitors(self, monitors_list: list):
        """Update active monitors display."""
        self.monitors_text.configure(state="normal")
        self.monitors_text.delete("1.0", "end")

        if not monitors_list:
            self.monitors_text.insert("end", "No active monitors\n")
        else:
            for monitor in monitors_list:
                line = f"• {monitor['handle']:<30} | {monitor['status']:<15} | Polls: {monitor['polls']}\n"
                self.monitors_text.insert("end", line)

        self.monitors_text.configure(state="disabled")


class SettingsFrame:
    """Global settings panel."""

    def __init__(self, parent, parent_gui):
        self.parent = parent
        self.parent_gui = parent_gui
        self.frame = ttk.Frame(parent, padding=10)

        self._build_ui()

    def _build_ui(self):
        # Title
        title = ttk.Label(self.frame, text="Settings", font=("Segoe UI", 16, "bold"))
        title.pack(anchor="w", pady=(0, 20))

        # Monitoring Settings
        monitor_frame = ttk.LabelFrame(self.frame, text="Monitoring Settings", padding=10)
        monitor_frame.pack(fill="x", pady=(0, 10))

        ttk.Label(monitor_frame, text="Poll interval (ms):").grid(row=0, column=0, sticky="w", pady=5)
        ttk.Spinbox(monitor_frame, textvariable=self.parent_gui.interval_var,
                    from_=100, to=60000, width=10).grid(row=0, column=1, sticky="w", padx=(10, 0))

        ttk.Label(monitor_frame, text="Quantity:").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Spinbox(monitor_frame, textvariable=self.parent_gui.qty_var,
                    from_=1, to=99, width=10).grid(row=1, column=1, sticky="w", padx=(10, 0))

        ttk.Label(monitor_frame, text="Timeout (sec):").grid(row=2, column=0, sticky="w", pady=5)
        ttk.Spinbox(monitor_frame, textvariable=self.parent_gui.timeout_var,
                    from_=1, to=30, increment=0.5, width=10).grid(row=2, column=1, sticky="w", padx=(10, 0))

        # Auto-Checkout Settings
        checkout_frame = ttk.LabelFrame(self.frame, text="Auto-Checkout Settings", padding=10)
        checkout_frame.pack(fill="x", pady=(0, 10))

        ttk.Checkbutton(checkout_frame, text="Enable auto-checkout",
                        variable=self.parent_gui.auto_checkout_var).pack(anchor="w", pady=5)

        ttk.Label(checkout_frame, text="Auto-checkout timeout (sec):").pack(anchor="w", pady=5)
        ttk.Spinbox(checkout_frame, textvariable=self.parent_gui.auto_checkout_timeout_var,
                    from_=5, to=120, width=10).pack(anchor="w", padx=(20, 0))

        ttk.Checkbutton(checkout_frame, text="Run browser in headless mode",
                        variable=self.parent_gui.headless_var).pack(anchor="w", pady=5)

        # Alert Settings
        alert_frame = ttk.LabelFrame(self.frame, text="Alert Settings", padding=10)
        alert_frame.pack(fill="x", pady=(0, 10))

        ttk.Checkbutton(alert_frame, text="Open browser on availability",
                        variable=self.parent_gui.browser_var).pack(anchor="w", pady=5)

        ttk.Checkbutton(alert_frame, text="Sound alert",
                        variable=self.parent_gui.sound_var).pack(anchor="w", pady=5)

        # CAPTCHA Settings
        captcha_frame = ttk.LabelFrame(self.frame, text="CAPTCHA Settings", padding=10)
        captcha_frame.pack(fill="x", pady=(0, 10))

        ttk.Checkbutton(captcha_frame, text="Enable CAPTCHA solving",
                        variable=self.parent_gui.captcha_enabled_var).pack(anchor="w", pady=5)

        ttk.Label(captcha_frame, text="CAPTCHA solver:").pack(anchor="w", pady=5)

        solver_frame = ttk.Frame(captcha_frame)
        solver_frame.pack(anchor="w", padx=(20, 0))

        ttk.Radiobutton(solver_frame, text="Auto", variable=self.parent_gui.captcha_solver_var,
                        value="auto").pack(anchor="w")
        ttk.Radiobutton(solver_frame, text="Manual", variable=self.parent_gui.captcha_solver_var,
                        value="manual").pack(anchor="w")
        ttk.Radiobutton(solver_frame, text="2Captcha API", variable=self.parent_gui.captcha_solver_var,
                        value="2captcha").pack(anchor="w")


class MonitorTab:
    """Per-product monitoring tab with its own log, controls, and worker thread."""

    def __init__(self, parent, parent_gui, tab_number: int, initial_url: str = ""):
        self.parent = parent
        self.parent_gui = parent_gui
        self.root = parent_gui.root

        self.stop_event = threading.Event()
        self.worker_thread = None
        self.session = requests.Session()

        self.frame = ttk.Frame(parent, padding=10)
        self.tab_number = tab_number
        self.handle = ""
        self.status = "Idle"
        self.poll_count = 0

        self._build_tab_ui(initial_url)
        self._set_status("Idle")

    def _build_tab_ui(self, initial_url: str):
        # Title
        title = ttk.Label(self.frame, text=f"Product Monitor #{self.tab_number}", font=("Segoe UI", 14, "bold"))
        title.pack(anchor="w", pady=(0, 10))

        # URL + buttons row
        url_frame = ttk.Frame(self.frame)
        url_frame.pack(fill="x", pady=(0, 10))

        ttk.Label(url_frame, text="Product URL:").pack(side="left")
        self.url_var = tk.StringVar(value=initial_url)
        self.url_entry = ttk.Entry(url_frame, textvariable=self.url_var, width=50)
        self.url_entry.pack(side="left", fill="x", expand=True, padx=(5, 5))

        self.start_btn = ttk.Button(url_frame, text="Start", width=10, command=self._start)
        self.start_btn.pack(side="left", padx=(0, 5))

        self.stop_btn = ttk.Button(url_frame, text="Stop", width=10, command=self._stop, state="disabled")
        self.stop_btn.pack(side="left")

        # Log area
        log_frame = ttk.LabelFrame(self.frame, text="Log", padding=5)
        log_frame.pack(fill="both", expand=True, pady=(0, 10))

        self.log = ScrolledText(log_frame, height=20, width=80, state="disabled", font=("Consolas", 9))
        self.log.pack(fill="both", expand=True)

        # Status bar
        self.status_var = tk.StringVar()
        ttk.Label(self.frame, textvariable=self.status_var, relief="sunken", anchor="w",
                  padding=(5, 2)).pack(fill="x")

    def _log(self, msg: str):
        """Log message to this tab's log."""
        timestamp = time.strftime("%H:%M:%S")
        line = f"[{timestamp}] {msg}\n"
        self.root.after(0, self._append_log, line)

        # Also log to dashboard
        self.parent_gui.dashboard.add_activity(f"[Product {self.tab_number}] {msg}")

    def _append_log(self, line: str):
        self.log.configure(state="normal")
        self.log.insert("end", line)
        self.log.see("end")
        self.log.configure(state="disabled")

    def _set_status(self, text: str):
        self.status = text
        self.root.after(0, self.status_var.set, f"Status: {text}")
        self.parent_gui.update_monitors_display()

    def _start(self):
        """Start monitoring."""
        url = self.url_var.get().strip()
        if not url:
            self._log("ERROR: Product URL is required.")
            messagebox.showerror("Error", "Please enter a product URL")
            return

        try:
            self.handle = extract_handle(url)
        except ValueError as e:
            self._log(f"ERROR: {e}")
            messagebox.showerror("Error", str(e))
            return

        interval_ms = self.parent_gui.interval_var.get()
        if interval_ms < 100:
            self._log("ERROR: Poll interval must be at least 100 ms.")
            messagebox.showerror("Error", "Poll interval must be at least 100 ms")
            return

        self.stop_event.clear()
        self.session = requests.Session()
        self.poll_count = 0

        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.url_entry.configure(state="disabled")
        self._set_status("Monitoring")
        self._log(f"Started - polling '{self.handle}' every {interval_ms}ms")

        # Update dashboard
        self.parent_gui.dashboard.update_status(product_name=self.handle, status="Monitoring")

        qty = self.parent_gui.qty_var.get()
        timeout = self.parent_gui.timeout_var.get()

        self.worker_thread = threading.Thread(
            target=self._poll_worker,
            args=(self.handle, interval_ms / 1000.0, qty, timeout),
            daemon=True,
        )
        self.worker_thread.start()

    def _stop(self):
        """Stop monitoring."""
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

    def _poll_worker(self, handle: str, interval_s: float, quantity: int, timeout: float):
        """Worker thread for polling product availability."""
        while not self.stop_event.is_set():
            self.poll_count += 1
            try:
                product = fetch_product(self.session, handle, timeout=timeout)
                available = check_availability(product)
            except Exception as e:
                self._log(f"Poll #{self.poll_count} - error: {e}")
                self.parent_gui.update_monitors_display()
                if self.stop_event.wait(interval_s):
                    return
                continue

            if available:
                self._on_available(product, available, quantity)
                return

            self._log(f"Poll #{self.poll_count} - not available yet")
            self.parent_gui.update_monitors_display()

            if self.stop_event.wait(interval_s):
                return

    def _on_available(self, product: dict, variants: list[dict], quantity: int):
        """Handle product availability."""
        product_title = product.get("title", "Unknown")
        variant = variants[0]

        self._set_status("Available!")
        self._log(f"AVAILABLE! {product_title} - {variant['title']} - ${variant['price']}")

        # Update dashboard
        self.parent_gui.dashboard.update_status(status="Available")

        # Alerts
        if self.parent_gui.sound_var.get():
            alert_sound()

        notify(product_title, variant["title"], variant["price"])

        # Checkout
        config = {
            "auto_checkout": self.parent_gui.auto_checkout_var.get(),
            "auto_checkout_timeout": self.parent_gui.auto_checkout_timeout_var.get(),
            "captcha_enabled": self.parent_gui.captcha_enabled_var.get(),
            "captcha_solver_type": self.parent_gui.captcha_solver_var.get(),
            "headless_browser": self.parent_gui.headless_var.get(),
        }

        if config["auto_checkout"]:
            self._set_status("Checking Out")
            self.parent_gui.dashboard.update_status(status="Checking Out")
            self._log("Starting auto-checkout...")

            result = perform_checkout(variant["id"], quantity, config)

            if result.get("success"):
                self._log(f"✓ {result['message']}")
                self._set_status("Complete")
                self.parent_gui.dashboard.update_status(status="Complete")
            else:
                self._log(f"✗ {result['message']}")
                self._set_status("Error")
                self.parent_gui.dashboard.update_status(status="Error")

        else:
            # Manual checkout
            if self.parent_gui.browser_var.get():
                url = perform_checkout(variant["id"], quantity, config).get("url", "")
                self._log(f"Browser opened -> {url}")
            else:
                url = build_checkout_url(variant["id"], quantity)
                self._log(f"Checkout URL: {url}")

            self._log("Complete checkout manually in your browser. Good luck!")
            self._set_status("Complete")
            self.parent_gui.dashboard.update_status(status="Complete")

        self.root.after(0, lambda: self.start_btn.configure(state="normal"))
        self.root.after(0, lambda: self.stop_btn.configure(state="disabled"))
        self.root.after(0, lambda: self.url_entry.configure(state="normal"))


class CollectongGUI:
    """Main GUI application with sidebar navigation."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Collectong Bot")
        self.root.geometry("1000x700")
        self.root.resizable(True, True)

        self.product_tabs = []
        self.current_view = None

        self._load_initial_config()
        self._build_ui()
        self._show_view("dashboard")

    def _load_initial_config(self):
        """Load initial configuration."""
        try:
            cfg = load_config()
        except Exception as e:
            logger.warning(f"Could not load config: {e}")
            cfg = dict(DEFAULT_CONFIG)
        self.initial_config = cfg

    def _build_ui(self):
        """Build the main UI layout."""
        cfg = self.initial_config

        # Create variables for settings
        self.interval_var = tk.IntVar(value=cfg.get("poll_interval_ms", 500))
        self.qty_var = tk.IntVar(value=cfg.get("quantity", 1))
        self.timeout_var = tk.DoubleVar(value=cfg.get("timeout_s", 3.0))
        self.browser_var = tk.BooleanVar(value=cfg.get("open_browser", True))
        self.sound_var = tk.BooleanVar(value=cfg.get("sound_alert", True))
        self.auto_checkout_var = tk.BooleanVar(value=cfg.get("auto_checkout", False))
        self.auto_checkout_timeout_var = tk.IntVar(value=cfg.get("auto_checkout_timeout", 30))
        self.captcha_enabled_var = tk.BooleanVar(value=cfg.get("captcha_enabled", False))
        self.captcha_solver_var = tk.StringVar(value=cfg.get("captcha_solver_type", "manual"))
        self.headless_var = tk.BooleanVar(value=cfg.get("headless_browser", False))

        # Get donation URL from protected source (not config.json)
        # This prevents casual changes - see donation.py for details
        self.donation_url = get_donation_url()

        # Top bar with title and donate button
        top_frame = ttk.Frame(self.root, padding=5)
        top_frame.pack(fill="x", side="top")

        ttk.Label(top_frame, text="Collectong Bot", font=("Segoe UI", 14, "bold")).pack(side="left")

        # Donation button - always visible (LICENSE requirement)
        try:
            # Try to use coffee emoji (may not work on all systems)
            donate_btn = ttk.Button(top_frame, text="\u2615 Donate", command=self._open_donation)
        except:
            # Fallback to plain text
            donate_btn = ttk.Button(top_frame, text="Donate", command=self._open_donation)
        donate_btn.pack(side="right", padx=5)

        # Main container with sidebar and content
        main_container = ttk.PanedWindow(self.root, orient="horizontal")
        main_container.pack(fill="both", expand=True, padx=5, pady=5)

        # Left sidebar
        sidebar = ttk.Frame(main_container, width=150)
        main_container.add(sidebar, weight=0)

        # Sidebar navigation
        ttk.Label(sidebar, text="Navigation", font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(5, 10), padx=5)

        self.nav_buttons = {}

        nav_items = [
            ("dashboard", "Dashboard"),
            ("products", "Products"),
            ("settings", "Settings"),
            ("logs", "Logs"),
        ]

        for view_id, label in nav_items:
            btn = ttk.Button(sidebar, text=label, width=18, command=lambda v=view_id: self._show_view(v))
            btn.pack(anchor="w", padx=5, pady=2)
            self.nav_buttons[view_id] = btn

        # Add product button
        ttk.Separator(sidebar, orient="horizontal").pack(fill="x", pady=10)
        ttk.Button(sidebar, text="+ Add Product", command=self._add_product).pack(anchor="w", padx=5, pady=2)

        # Right content area
        self.content_area = ttk.Frame(main_container)
        main_container.add(self.content_area, weight=1)

        # Create view frames
        self.dashboard = DashboardFrame(self.content_area, self)
        self.settings = SettingsFrame(self.content_area, self)

        # Products container (will hold product monitor tabs)
        self.products_container = ttk.Frame(self.content_area, padding=10)
        products_title = ttk.Label(self.products_container, text="Product Monitors", font=("Segoe UI", 16, "bold"))
        products_title.pack(anchor="w", pady=(0, 10))

        self.products_notebook = ttk.Notebook(self.products_container)
        self.products_notebook.pack(fill="both", expand=True)

        # Logs view
        self.logs_container = ttk.Frame(self.content_area, padding=10)
        logs_title = ttk.Label(self.logs_container, text="Application Logs", font=("Segoe UI", 16, "bold"))
        logs_title.pack(anchor="w", pady=(0, 10))

        self.logs_text = ScrolledText(self.logs_container, height=30, width=80, state="disabled", font=("Consolas", 9))
        self.logs_text.pack(fill="both", expand=True)

        # View storage - Must be created BEFORE adding products
        self.views = {
            "dashboard": self.dashboard.frame,
            "products": self.products_container,
            "settings": self.settings.frame,
            "logs": self.logs_container,
        }

        # Add first product tab (after views dict is created)
        self._add_product(initial_url=cfg.get("product_url", ""))

    def _show_view(self, view_name: str):
        """Show the selected view."""
        # Hide current view
        if self.current_view:
            self.views[self.current_view].pack_forget()

        # Show new view
        self.views[view_name].pack(fill="both", expand=True)
        self.current_view = view_name

        # Update button states
        for name, btn in self.nav_buttons.items():
            if name == view_name:
                btn.state(["pressed"])
            else:
                btn.state(["!pressed"])

    def _add_product(self, initial_url: str = ""):
        """Add a new product monitor tab."""
        tab_number = len(self.product_tabs) + 1
        tab = MonitorTab(self.products_notebook, self, tab_number, initial_url)
        self.product_tabs.append(tab)
        self.products_notebook.add(tab.frame, text=f"Product {tab_number}")
        self.products_notebook.select(tab.frame)

        # Switch to products view
        if self.current_view != "products":
            self._show_view("products")

    def _open_donation(self):
        """Open donation URL in browser (LICENSE requirement)."""
        webbrowser.open(self.donation_url)

    def update_monitors_display(self):
        """Update the dashboard monitors display."""
        monitors_list = []
        for tab in self.product_tabs:
            monitors_list.append({
                "handle": tab.handle or f"Product {tab.tab_number}",
                "status": tab.status,
                "polls": tab.poll_count,
            })

        self.dashboard.update_monitors(monitors_list)


def main():
    """Main entry point."""
    # Setup logging
    setup_logging(console=False, file_logging=True)

    root = tk.Tk()
    app = CollectongGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
