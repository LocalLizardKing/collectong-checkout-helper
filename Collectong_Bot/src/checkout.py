import sys
import webbrowser

STORE_BASE = "https://collectong.com"


def build_checkout_url(variant_id: int, quantity: int = 1) -> str:
    """Build Shopify direct-to-checkout URL."""
    return f"{STORE_BASE}/cart/{variant_id}:{quantity}"


def open_checkout(variant_id: int, quantity: int = 1) -> str:
    """Open the direct checkout URL in the default browser. Returns the URL."""
    url = build_checkout_url(variant_id, quantity)
    webbrowser.open(url)
    return url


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
