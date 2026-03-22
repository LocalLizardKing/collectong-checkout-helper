import logging
import sys
import webbrowser

STORE_BASE = "https://collectong.com"

logger = logging.getLogger(__name__)


def build_checkout_url(variant_id: int, quantity: int = 1) -> str:
    """Build Shopify direct-to-checkout URL."""
    return f"{STORE_BASE}/cart/{variant_id}:{quantity}"


def open_checkout(variant_id: int, quantity: int = 1) -> str:
    """Open the direct checkout URL in the default browser. Returns the URL."""
    url = build_checkout_url(variant_id, quantity)
    webbrowser.open(url)
    return url


def auto_checkout_with_browser(variant_id: int, quantity: int, config: dict) -> dict:
    """
    Perform automated checkout using browser automation.

    Args:
        variant_id: Shopify variant ID
        quantity: Number of items
        config: Configuration dictionary with auto-checkout settings

    Returns:
        Dict with success status, message, and screenshots
    """
    try:
        from .auto_checkout import auto_checkout_flow
        logger.info(f"Starting auto-checkout for variant {variant_id}, quantity {quantity}")
        result = auto_checkout_flow(variant_id, quantity, config)
        return result

    except ImportError as e:
        logger.error(f"Auto-checkout dependencies not installed: {e}")
        return {
            "success": False,
            "message": "Auto-checkout dependencies missing. Install with: pip install -r requirements.txt",
            "screenshots": [],
        }

    except Exception as e:
        logger.error(f"Auto-checkout failed with error: {e}", exc_info=True)
        return {
            "success": False,
            "message": f"Auto-checkout error: {str(e)}",
            "screenshots": [],
        }


def perform_checkout(variant_id: int, quantity: int, config: dict) -> dict:
    """
    Main checkout function that routes to auto or manual checkout.

    Args:
        variant_id: Shopify variant ID
        quantity: Number of items
        config: Configuration dictionary

    Returns:
        Dict with success status and details
    """
    auto_checkout_enabled = config.get("auto_checkout", False)

    if auto_checkout_enabled:
        logger.info("Auto-checkout is enabled - attempting automated checkout")
        result = auto_checkout_with_browser(variant_id, quantity, config)

        # If auto-checkout fails, fall back to manual
        if not result["success"] and "dependencies missing" not in result["message"]:
            logger.warning("Auto-checkout failed, falling back to manual checkout")
            url = open_checkout(variant_id, quantity)
            return {
                "success": True,
                "message": f"Auto-checkout failed, opened browser for manual checkout: {url}",
                "url": url,
                "fallback": True,
            }

        return result

    else:
        # Manual checkout mode
        logger.info("Manual checkout mode - opening browser")
        url = open_checkout(variant_id, quantity)
        return {
            "success": True,
            "message": f"Checkout URL opened in browser: {url}",
            "url": url,
            "manual": True,
        }


def alert_sound():
    """Play a terminal bell sound."""
    sys.stdout.write("\a")
    sys.stdout.flush()


def notify(product_title: str, variant_title: str, price: str):
    """Try to show a desktop notification. Falls back silently."""
    try:
        from plyer import notification

        notification.notify(
            title="Collectong Bot — Item Available!",
            message=f"{product_title} ({variant_title}) — ${price}",
            timeout=10,
        )
    except Exception:
        pass
