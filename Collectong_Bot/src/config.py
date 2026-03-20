import json
import os
import re

DEFAULT_CONFIG = {
    "product_url": "",
    "poll_interval_ms": 500,
    "quantity": 1,
    "open_browser": True,
    "sound_alert": True,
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

    if not config.get("product_url"):
        raise ValueError("'product_url' is required in config.json")

    config["handle"] = extract_handle(config["product_url"])
    config["poll_interval_s"] = config["poll_interval_ms"] / 1000.0

    if config["quantity"] < 1:
        raise ValueError("'quantity' must be at least 1")

    return config
