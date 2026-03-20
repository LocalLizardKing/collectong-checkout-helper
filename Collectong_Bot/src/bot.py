import argparse
import sys
import time

from config import load_config
from monitor import poll_until_available
from checkout import open_checkout, alert_sound, notify


def print_banner(config: dict):
    print("=" * 50)
    print("  Collectong Bot")
    print("=" * 50)
    print(f"  Product : {config['handle']}")
    print(f"  Polling : every {config['poll_interval_ms']}ms")
    print(f"  Quantity: {config['quantity']}")
    print("=" * 50)
    print()


def on_poll(count: int):
    """Called after each unsuccessful poll."""
    timestamp = time.strftime("%H:%M:%S")
    print(f"\r  [{timestamp}] Poll #{count} - not available yet", end="", flush=True)


def run(config: dict):
    print_banner(config)
    print("Monitoring for availability... (Ctrl+C to stop)\n")

    product, available = poll_until_available(
        handle=config["handle"],
        poll_interval_s=config["poll_interval_s"],
        on_poll=on_poll,
    )

    # Clear the polling line
    print("\r" + " " * 60)

    product_title = product.get("title", config["handle"])
    variant = available[0]  # Use the first available variant

    print(f"\n  AVAILABLE!")
    print(f"  Product : {product_title}")
    print(f"  Variant : {variant['title']}")
    print(f"  Price   : ${variant['price']}")
    print()

    if config.get("sound_alert"):
        alert_sound()

    notify(product_title, variant["title"], variant["price"])

    if config.get("open_browser", True):
        url = open_checkout(variant["id"], config["quantity"])
        print(f"  Browser opened -> {url}")
    else:
        from checkout import build_checkout_url
        url = build_checkout_url(variant["id"], config["quantity"])
        print(f"  Checkout URL: {url}")

    print("\n  Complete checkout manually in your browser. Good luck!")


def main():
    parser = argparse.ArgumentParser(description="Collectong Bot - Steelbook availability monitor")
    parser.add_argument("--url", help="Product URL (overrides config.json)")
    parser.add_argument("--interval", type=int, help="Poll interval in ms (overrides config.json)")
    parser.add_argument("--quantity", type=int, help="Quantity (overrides config.json)")
    parser.add_argument("--config", help="Path to config.json")
    parser.add_argument("--no-browser", action="store_true", help="Don't open browser, just print URL")
    args = parser.parse_args()

    try:
        config = load_config(args.config)
    except (FileNotFoundError, ValueError) as e:
        print(f"Config error: {e}", file=sys.stderr)
        sys.exit(1)

    # Apply CLI overrides
    if args.url:
        config["product_url"] = args.url
        from config import extract_handle
        config["handle"] = extract_handle(args.url)
    if args.interval:
        config["poll_interval_ms"] = args.interval
        config["poll_interval_s"] = args.interval / 1000.0
    if args.quantity:
        config["quantity"] = args.quantity
    if args.no_browser:
        config["open_browser"] = False

    try:
        run(config)
    except KeyboardInterrupt:
        print("\n\nStopped by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
