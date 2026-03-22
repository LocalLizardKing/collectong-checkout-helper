import logging
import time
import requests

STORE_BASE = "https://collectong.com"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "application/json",
}

MAX_RETRIES = 5
BACKOFF_BASE_S = 2.0

logger = logging.getLogger(__name__)


def build_product_url(handle: str) -> str:
    # Use .js endpoint - it includes the 'available' field on variants,
    # unlike .json which omits it.
    return f"{STORE_BASE}/products/{handle}.js"


def fetch_product(session: requests.Session, handle: str, timeout: float = 3) -> dict:
    """Fetch product JSON from Shopify API. Raises on persistent failure."""
    url = build_product_url(handle)

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = session.get(url, headers=HEADERS, timeout=timeout)

            if resp.status_code == 429:
                wait = BACKOFF_BASE_S * attempt
                logger.warning(f"Rate limited - waiting {wait:.1f}s...")
                time.sleep(wait)
                continue

            resp.raise_for_status()
            return resp.json()

        except requests.RequestException as e:
            if attempt == MAX_RETRIES:
                raise
            wait = BACKOFF_BASE_S * attempt
            logger.warning(f"Request error ({e}) - retrying in {wait:.1f}s...")
            time.sleep(wait)

    raise RuntimeError("Exhausted retries fetching product data")


def format_price(price_cents) -> str:
    """Convert price from cents (int) or dollars (str) to display string."""
    if isinstance(price_cents, int):
        return f"{price_cents / 100:.2f}"
    return str(price_cents)


def check_availability(product: dict) -> list[dict]:
    """Return list of available variants (each with id, title, price)."""
    available = []
    for v in product.get("variants", []):
        if v.get("available"):
            available.append({
                "id": v["id"],
                "title": v.get("title", "Default"),
                "price": format_price(v.get("price", 0)),
            })
    return available


def poll_until_available(
    handle: str,
    poll_interval_s: float,
    on_poll: callable = None,
) -> tuple[dict, list[dict]]:
    """
    Poll product endpoint until at least one variant is available.

    Returns (product_data, available_variants).
    Calls on_poll(poll_count) after each unsuccessful check if provided.
    """
    session = requests.Session()
    poll_count = 0

    while True:
        poll_count += 1
        product = fetch_product(session, handle)
        available = check_availability(product)

        if available:
            return product, available

        if on_poll:
            on_poll(poll_count)

        time.sleep(poll_interval_s)
