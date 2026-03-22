import json
import os
import re
from urllib.parse import urlparse

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv is optional

DEFAULT_CONFIG = {
    "product_url": "",
    "poll_interval_ms": 500,
    "quantity": 1,
    "open_browser": True,
    "sound_alert": True,
    "auto_checkout": False,
    "auto_checkout_timeout": 30,
    "captcha_enabled": False,
    "captcha_solver_type": "manual",
    "donation_url": "",
    "headless_browser": False,
}

CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "config.json")


def extract_handle(product_url: str) -> str:
    """Extract the product handle from a collectong.com product URL."""
    match = re.search(r"collectong\.com/(?:collections/[^/]+/)?products/([^/?#]+)", product_url)
    if not match:
        raise ValueError(
            f"Could not extract product handle from URL: {product_url}\n"
            "Expected formats:\n"
            "  https://collectong.com/products/<handle>\n"
            "  https://collectong.com/collections/<collection>/products/<handle>"
        )
    return match.group(1)


def validate_url(url: str) -> bool:
    """Validate URL format."""
    if not url:
        return True  # Empty is allowed for optional fields
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False


def load_env_vars() -> dict:
    """Load optional environment variables."""
    env_vars = {}

    # Optional: 2Captcha API key
    twocaptcha_key = os.getenv("TWOCAPTCHA_API_KEY")
    if twocaptcha_key:
        env_vars["twocaptcha_api_key"] = twocaptcha_key

    # Optional: Donation URL (can override config.json)
    donation_url = os.getenv("DONATION_URL")
    if donation_url:
        env_vars["donation_url"] = donation_url

    return env_vars


def load_config(config_path: str | None = None) -> dict:
    """Load and validate configuration from config.json."""
    path = config_path or CONFIG_PATH
    config = dict(DEFAULT_CONFIG)

    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            user_config = json.load(f)
        config.update(user_config)
    else:
        raise FileNotFoundError(
            f"Config file not found: {path}\n"
            "Create a config.json with at least a 'product_url' field."
        )

    # Merge environment variables (they override config.json)
    env_vars = load_env_vars()
    config.update(env_vars)

    if not config.get("product_url"):
        raise ValueError("'product_url' is required in config.json")

    config["handle"] = extract_handle(config["product_url"])
    config["poll_interval_s"] = config["poll_interval_ms"] / 1000.0

    # Validation
    if config["quantity"] < 1:
        raise ValueError("'quantity' must be at least 1")

    if config["auto_checkout_timeout"] < 5:
        raise ValueError("'auto_checkout_timeout' must be at least 5 seconds")

    if config["captcha_solver_type"] not in ["manual", "2captcha", "auto"]:
        raise ValueError("'captcha_solver_type' must be 'manual', '2captcha', or 'auto'")

    # Validate donation URL if provided
    donation_url = config.get("donation_url", "")
    if donation_url and not validate_url(donation_url):
        raise ValueError(f"Invalid donation_url format: {donation_url}")

    return config
