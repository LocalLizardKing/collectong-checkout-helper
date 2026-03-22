# Developer Guide - Collectong Bot

Quick reference for developers working on or extending the Collectong Bot.

## Quick Start for Developers

```bash
# Clone and setup
git clone <repo-url>
cd collectong-checkout-helper
pip install -r Collectong_Bot/requirements.txt

# Run
python run.py

# Or use module syntax
python -m Collectong_Bot.src.gui
```

## Project Structure

```
Collectong_Bot/
├── src/
│   ├── gui.py              # Main GUI - CollectongGUI, DashboardFrame, SettingsFrame, MonitorTab
│   ├── monitor.py          # Product monitoring - fetch_product(), check_availability()
│   ├── checkout.py         # Checkout routing - perform_checkout()
│   ├── auto_checkout.py    # Selenium automation - auto_checkout_flow()
│   ├── captcha_solver.py   # CAPTCHA handling - solve_captcha()
│   ├── config.py           # Config management - load_config()
│   └── logger.py           # Logging setup - setup_logging()
├── config.json             # User configuration
└── requirements.txt        # Python dependencies
```

## Key Classes

### `CollectongGUI` (gui.py)
Main application window with sidebar navigation.

**Important attributes:**
- `dashboard`: DashboardFrame instance
- `settings`: SettingsFrame instance
- `product_tabs`: List of MonitorTab instances
- `*_var`: Tkinter variables for settings

**Key methods:**
- `_show_view(view_name)`: Switch between Dashboard/Products/Settings/Logs
- `_add_product()`: Create new product monitor tab
- `update_monitors_display()`: Refresh dashboard monitor list

### `DashboardFrame` (gui.py)
Real-time checkout progress and activity tracking.

**Key methods:**
- `update_status(product, status, progress)`: Update checkout progress
- `add_activity(message)`: Add to activity log
- `update_monitors(monitors_list)`: Refresh active monitors list

### `MonitorTab` (gui.py)
Per-product monitoring instance (runs in thread).

**Important attributes:**
- `handle`: Product handle (extracted from URL)
- `status`: Current status (Idle/Monitoring/Available/etc.)
- `poll_count`: Number of polls performed
- `stop_event`: Threading.Event for graceful shutdown
- `worker_thread`: Thread running `_poll_worker()`

**Key methods:**
- `_start()`: Begin monitoring (creates worker thread)
- `_stop()`: Stop monitoring (sets stop_event)
- `_poll_worker()`: Main polling loop (runs in thread)
- `_on_available()`: Called when product becomes available

### `auto_checkout_flow()` (auto_checkout.py)
Main Selenium automation orchestrator.

**Returns:** `dict` with:
- `success`: bool
- `message`: str
- `screenshots`: list[str]

**Flow:**
1. `setup_driver()` - Initialize Chrome
2. `navigate_to_checkout()` - Go to cart
3. `solve_captcha()` - Handle CAPTCHA if present
4. `click_paypal_button()` - Find and click PayPal
5. `handle_paypal_popup()` - Switch to PayPal window
6. `confirm_paypal_checkout()` - Click confirm
7. `take_screenshot()` - Capture screenshots throughout

## Configuration

### config.json Schema
```json
{
  "product_url": "string (required)",
  "poll_interval_ms": "int (100-60000, default: 500)",
  "quantity": "int (1-99, default: 1)",
  "open_browser": "bool (default: true)",
  "sound_alert": "bool (default: true)",
  "auto_checkout": "bool (default: false)",
  "auto_checkout_timeout": "int (5-120, default: 30)",
  "captcha_enabled": "bool (default: false)",
  "captcha_solver_type": "enum: manual|2captcha|auto (default: manual)",
  "donation_url": "string (optional)",
  "headless_browser": "bool (default: false)"
}
```

### .env Schema
```
TWOCAPTCHA_API_KEY=string (optional)
DONATION_URL=string (optional)
```

## Adding New Features

### Add New Payment Method

1. **Update `auto_checkout.py`**:
   ```python
   def click_stripe_button(driver, timeout=10):
       selectors = [
           "button[data-stripe='true']",
           ".stripe-checkout-button",
           # Add more selectors
       ]
       # Implementation...

   def confirm_stripe_checkout(driver, timeout=15):
       # Implementation...
   ```

2. **Update config schema** in `config.py`:
   ```python
   DEFAULT_CONFIG = {
       # ...
       "payment_method": "paypal",  # or "stripe"
   }
   ```

3. **Update GUI** in `gui.py` SettingsFrame:
   ```python
   ttk.Label(frame, text="Payment method:").pack()
   ttk.Radiobutton(frame, text="PayPal", variable=self.parent_gui.payment_var,
                   value="paypal").pack()
   ttk.Radiobutton(frame, text="Stripe", variable=self.parent_gui.payment_var,
                   value="stripe").pack()
   ```

### Add New CAPTCHA Solver

1. **Create solver function** in `captcha_solver.py`:
   ```python
   def solve_captcha_my_service(driver):
       """Solve using my custom service."""
       api_key = os.getenv("MY_SERVICE_API_KEY")
       if not api_key:
           return solve_captcha_manual(driver)

       # Implement API integration
       # ...
       return True  # or False
   ```

2. **Update router** in `solve_captcha()`:
   ```python
   elif captcha_type == "myservice":
       return solve_captcha_my_service(driver)
   ```

3. **Update config**:
   ```python
   if config["captcha_solver_type"] not in ["manual", "2captcha", "auto", "myservice"]:
       raise ValueError(...)
   ```

### Add New GUI View

1. **Create Frame class** in `gui.py`:
   ```python
   class AnalyticsFrame:
       def __init__(self, parent, parent_gui):
           self.parent = parent
           self.parent_gui = parent_gui
           self.frame = ttk.Frame(parent, padding=10)
           self._build_ui()

       def _build_ui(self):
           title = ttk.Label(self.frame, text="Analytics",
                            font=("Segoe UI", 16, "bold"))
           title.pack(anchor="w", pady=(0, 10))
           # Add widgets...
   ```

2. **Instantiate in `_build_ui()`**:
   ```python
   self.analytics = AnalyticsFrame(self.content_area, self)
   ```

3. **Add to sidebar** in `_build_ui()`:
   ```python
   nav_items = [
       ("dashboard", "Dashboard"),
       ("products", "Products"),
       ("settings", "Settings"),
       ("analytics", "Analytics"),  # NEW
       ("logs", "Logs"),
   ]
   ```

4. **Add to views dict**:
   ```python
   self.views = {
       "dashboard": self.dashboard.frame,
       "products": self.products_container,
       "settings": self.settings.frame,
       "analytics": self.analytics.frame,  # NEW
       "logs": self.logs_container,
   }
   ```

## Debugging

### Enable Debug Logging

```python
# In logger.py
setup_logging(level=logging.DEBUG)
```

Or set environment variable:
```bash
export LOG_LEVEL=DEBUG  # Unix
set LOG_LEVEL=DEBUG     # Windows
```

### Check Selenium Output

Screenshots are saved to `Collectong_Bot/screenshots/` with timestamps.

View in order:
1. `*_01_cart_loaded.png`
2. `*_02_before_paypal_click.png`
3. `*_03_after_paypal_click.png`
4. etc.

### Monitor Thread Safety

Use this pattern for GUI updates from threads:
```python
def worker_function():
    # Do work...
    result = do_something()

    # Update GUI (thread-safe)
    root.after(0, lambda: label.config(text=result))
```

### Check Logs

```bash
# View latest log
tail -f Collectong_Bot/logs/bot.log

# Search for errors
grep ERROR Collectong_Bot/logs/bot.log

# Search for specific product
grep "pet-protector" Collectong_Bot/logs/bot.log
```

## Testing

### Unit Tests (to be added)

```python
# tests/test_config.py
import pytest
from Collectong_Bot.src.config import extract_handle, validate_url

def test_extract_handle():
    url = "https://collectong.com/products/test-item"
    assert extract_handle(url) == "test-item"

def test_validate_url():
    assert validate_url("https://example.com") == True
    assert validate_url("not-a-url") == False
```

Run with:
```bash
pytest tests/
```

### Manual Testing

Use `TESTING_CHECKLIST.md` for comprehensive testing.

### Test Auto-Checkout Without Buying

1. Use a test product
2. Monitor until available
3. Let automation run
4. Manually cancel at PayPal confirmation
5. Check screenshots to verify flow

## Performance Optimization

### Reduce Memory Usage

```python
# In monitor.py, close session when done
def _poll_worker(self, ...):
    try:
        # polling loop
        pass
    finally:
        self.session.close()
```

### Reduce CPU Usage

```python
# Increase poll interval for less aggressive monitoring
"poll_interval_ms": 2000  # 2 seconds instead of 500ms
```

### Optimize Selenium

```python
# In auto_checkout.py setup_driver()
options.add_argument("--disable-extensions")
options.add_argument("--disable-images")  # Faster page loads
```

## Common Gotchas

### 1. Thread Safety
❌ **Wrong:**
```python
# Directly updating GUI from thread
label.config(text="New value")
```

✅ **Right:**
```python
# Use root.after for thread-safe updates
root.after(0, lambda: label.config(text="New value"))
```

### 2. Selenium Selectors
❌ **Wrong:**
```python
# Single selector (fragile)
button = driver.find_element(By.CSS_SELECTOR, ".paypal-btn")
```

✅ **Right:**
```python
# Multiple selectors with fallback
selectors = [".paypal-btn", "button[name='paypal']", "#paypal-checkout"]
for selector in selectors:
    try:
        button = driver.find_element(By.CSS_SELECTOR, selector)
        break
    except NoSuchElementException:
        continue
```

### 3. Configuration Loading
❌ **Wrong:**
```python
# Direct access without defaults
interval = config["poll_interval_ms"]
```

✅ **Right:**
```python
# Use get() with defaults
interval = config.get("poll_interval_ms", 500)
```

### 4. Path Handling
❌ **Wrong:**
```python
# Hardcoded path separator
path = "Collectong_Bot/screenshots/test.png"
```

✅ **Right:**
```python
# Use pathlib for cross-platform paths
from pathlib import Path
path = Path(__file__).parent / "screenshots" / "test.png"
```

## Code Style

- **Formatting**: Follow PEP 8
- **Docstrings**: Use Google style
- **Type hints**: Use where helpful
- **Naming**:
  - Classes: `PascalCase`
  - Functions: `snake_case`
  - Constants: `UPPER_SNAKE_CASE`
  - Private: `_leading_underscore`

### Example Function

```python
def fetch_product(session: requests.Session, handle: str, timeout: float = 3) -> dict:
    """
    Fetch product JSON from Shopify API.

    Args:
        session: Requests session for connection pooling
        handle: Product handle (e.g., "limited-edition-item")
        timeout: Request timeout in seconds

    Returns:
        Product data dictionary from Shopify API

    Raises:
        requests.RequestException: On network errors
        RuntimeError: If all retries exhausted
    """
    # Implementation...
```

## Useful Resources

### Selenium Documentation
- [WebDriver API](https://selenium-python.readthedocs.io/)
- [Locating Elements](https://selenium-python.readthedocs.io/locating-elements.html)
- [Waits](https://selenium-python.readthedocs.io/waits.html)

### Tkinter Documentation
- [Official Docs](https://docs.python.org/3/library/tkinter.html)
- [ttk Themed Widgets](https://docs.python.org/3/library/tkinter.ttk.html)

### Shopify API
- [Product JSON endpoint](https://shopify.dev/docs/api/liquid/objects/product)
- Note: Using `.js` endpoint instead of `.json` for `available` field

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Make changes and test thoroughly
4. Update documentation if needed
5. Commit with clear messages
6. Push and create a pull request

## License

MIT License - see LICENSE file for details.
