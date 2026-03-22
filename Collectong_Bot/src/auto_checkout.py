"""Automated checkout using Selenium WebDriver."""

import logging
import os
import time
from datetime import datetime
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

from .captcha_solver import solve_captcha

STORE_BASE = "https://collectong.com"

# Screenshot directory
SCREENSHOT_DIR = Path(__file__).parent.parent / "screenshots"
SCREENSHOT_DIR.mkdir(exist_ok=True)

logger = logging.getLogger(__name__)


def setup_driver(headless: bool = False) -> webdriver.Chrome:
    """
    Initialize Chrome WebDriver with anti-detection options.

    Args:
        headless: Run browser in headless mode (no visible window)

    Returns:
        Configured Chrome WebDriver instance
    """
    options = webdriver.ChromeOptions()

    # Anti-detection measures
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)

    # User agent
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    )

    # Performance options
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    if headless:
        options.add_argument("--headless=new")
        logger.info("Running in headless mode")

    # Auto-install ChromeDriver
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)

    # Set window size for consistency
    driver.set_window_size(1920, 1080)

    logger.info("Chrome WebDriver initialized successfully")
    return driver


def take_screenshot(driver: webdriver.Chrome, name: str) -> str:
    """
    Save a screenshot for debugging.

    Args:
        driver: Selenium WebDriver
        name: Descriptive name for the screenshot

    Returns:
        Path to saved screenshot
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{name}.png"
    filepath = SCREENSHOT_DIR / filename

    try:
        driver.save_screenshot(str(filepath))
        logger.info(f"Screenshot saved: {filepath}")
        return str(filepath)
    except Exception as e:
        logger.error(f"Failed to save screenshot: {e}")
        return ""


def navigate_to_checkout(driver: webdriver.Chrome, variant_id: int, quantity: int) -> bool:
    """
    Navigate to the checkout page with the product in cart.

    Args:
        driver: Selenium WebDriver
        variant_id: Shopify variant ID
        quantity: Number of items to add to cart

    Returns:
        True if successful, False otherwise
    """
    url = f"{STORE_BASE}/cart/{variant_id}:{quantity}"
    logger.info(f"Navigating to checkout: {url}")

    try:
        driver.get(url)
        take_screenshot(driver, "01_cart_loaded")

        # Wait for page to load
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )

        logger.info("Successfully loaded checkout page")
        return True

    except TimeoutException:
        logger.error("Timeout waiting for checkout page to load")
        take_screenshot(driver, "error_checkout_timeout")
        return False
    except Exception as e:
        logger.error(f"Error navigating to checkout: {e}")
        take_screenshot(driver, "error_navigation")
        return False


def click_paypal_button(driver: webdriver.Chrome, timeout: int = 10) -> bool:
    """
    Find and click the PayPal checkout button.

    Args:
        driver: Selenium WebDriver
        timeout: Maximum seconds to wait for button

    Returns:
        True if button clicked, False otherwise
    """
    logger.info("Looking for PayPal button...")

    # Common PayPal button selectors (Shopify themes vary)
    selectors = [
        # PayPal Express buttons
        "button[aria-label*='PayPal']",
        "button[name='paypal']",
        "button[data-paypal-button='true']",
        ".paypal-button",
        "button.shopify-payment-button__button--unbranded",
        "button[data-testid='Checkout-button']",
        # Generic checkout buttons that might trigger PayPal
        "button[name='checkout']",
        "input[name='checkout']",
        "button[type='submit'][value*='checkout']",
        # More specific Shopify selectors
        ".dynamic-checkout__content button",
        "[data-testid='dynamic-checkout-button']",
    ]

    for selector in selectors:
        try:
            logger.debug(f"Trying selector: {selector}")
            button = WebDriverWait(driver, 2).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
            )

            take_screenshot(driver, "02_before_paypal_click")
            button.click()
            logger.info(f"Clicked PayPal button using selector: {selector}")
            time.sleep(2)  # Wait for PayPal to load
            take_screenshot(driver, "03_after_paypal_click")
            return True

        except (TimeoutException, NoSuchElementException):
            continue
        except Exception as e:
            logger.warning(f"Error with selector {selector}: {e}")
            continue

    logger.error("Could not find PayPal button with any known selector")
    take_screenshot(driver, "error_no_paypal_button")
    return False


def handle_paypal_popup(driver: webdriver.Chrome, timeout: int = 15) -> bool:
    """
    Switch to PayPal popup or iframe if it appears.

    Args:
        driver: Selenium WebDriver
        timeout: Maximum seconds to wait for PayPal window

    Returns:
        True if PayPal context found, False otherwise
    """
    logger.info("Checking for PayPal popup/iframe...")

    # Check for popup window
    try:
        WebDriverWait(driver, 5).until(lambda d: len(d.window_handles) > 1)
        original_window = driver.current_window_handle

        for window_handle in driver.window_handles:
            if window_handle != original_window:
                driver.switch_to.window(window_handle)
                logger.info("Switched to PayPal popup window")
                take_screenshot(driver, "04_paypal_popup")
                return True
    except TimeoutException:
        logger.debug("No popup window detected")

    # Check for iframe
    try:
        iframes = driver.find_elements(By.TAG_NAME, "iframe")
        for iframe in iframes:
            iframe_src = iframe.get_attribute("src") or ""
            if "paypal" in iframe_src.lower():
                driver.switch_to.frame(iframe)
                logger.info("Switched to PayPal iframe")
                take_screenshot(driver, "04_paypal_iframe")
                return True
    except Exception as e:
        logger.warning(f"Error checking for iframes: {e}")

    # PayPal might load in the same window
    logger.info("PayPal may be loading in the same window")
    return True


def confirm_paypal_checkout(driver: webdriver.Chrome, timeout: int = 15) -> bool:
    """
    Click the confirm/continue button in PayPal.

    Args:
        driver: Selenium WebDriver
        timeout: Maximum seconds to wait for confirm button

    Returns:
        True if button clicked, False otherwise
    """
    logger.info("Looking for PayPal confirm button...")

    # Wait for PayPal to load
    time.sleep(3)
    take_screenshot(driver, "05_paypal_loaded")

    # Common PayPal confirm button selectors
    selectors = [
        "button#payment-submit-btn",
        "button[name='confirm']",
        "button[id*='confirmButton']",
        "button[id*='continue']",
        "input[type='submit'][value*='Continue']",
        "input[type='submit'][value*='Confirm']",
        "button.paypal-button",
        "button[data-testid='continueButton']",
        # More generic fallbacks
        "button[type='submit']",
        "input[type='submit']",
    ]

    for selector in selectors:
        try:
            logger.debug(f"Trying selector: {selector}")
            button = WebDriverWait(driver, 2).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
            )

            # Check if this looks like a confirm button
            button_text = button.text.lower() if button.text else ""
            button_value = (button.get_attribute("value") or "").lower()

            if any(keyword in button_text or keyword in button_value
                   for keyword in ["continue", "confirm", "pay", "submit"]):
                take_screenshot(driver, "06_before_confirm_click")
                button.click()
                logger.info(f"Clicked PayPal confirm button: {selector}")
                time.sleep(2)
                take_screenshot(driver, "07_after_confirm_click")
                return True

        except (TimeoutException, NoSuchElementException):
            continue
        except Exception as e:
            logger.warning(f"Error with selector {selector}: {e}")
            continue

    logger.warning("Could not find PayPal confirm button - may need manual intervention")
    take_screenshot(driver, "warning_no_confirm_button")
    return False


def auto_checkout_flow(variant_id: int, quantity: int, config: dict) -> dict:
    """
    Main automated checkout orchestration.

    Args:
        variant_id: Shopify variant ID
        quantity: Number of items
        config: Configuration dictionary

    Returns:
        Dict with keys: success (bool), message (str), screenshots (list)
    """
    result = {
        "success": False,
        "message": "",
        "screenshots": [],
    }

    driver = None

    try:
        # Initialize browser
        headless = config.get("headless_browser", False)
        driver = setup_driver(headless=headless)

        timeout = config.get("auto_checkout_timeout", 30)
        captcha_enabled = config.get("captcha_enabled", False)
        captcha_solver_type = config.get("captcha_solver_type", "manual")

        # Step 1: Navigate to checkout
        if not navigate_to_checkout(driver, variant_id, quantity):
            result["message"] = "Failed to navigate to checkout page"
            return result

        # Step 2: Handle CAPTCHA if needed
        if captcha_enabled:
            logger.info("Checking for CAPTCHA...")
            if not solve_captcha(driver, captcha_solver_type):
                result["message"] = "Failed to solve CAPTCHA"
                take_screenshot(driver, "error_captcha_failed")
                return result

        # Step 3: Click PayPal button
        if not click_paypal_button(driver, timeout=timeout):
            result["message"] = "Failed to find or click PayPal button"
            return result

        # Step 4: Handle PayPal popup/iframe
        if not handle_paypal_popup(driver, timeout=timeout):
            result["message"] = "Failed to switch to PayPal window"
            return result

        # Step 5: Confirm PayPal checkout
        if not confirm_paypal_checkout(driver, timeout=timeout):
            result["message"] = "Could not complete PayPal confirmation automatically"
            result["success"] = True  # Partial success - user can finish manually
            logger.warning("Auto-checkout completed partially - manual confirmation needed")
            return result

        # Success!
        result["success"] = True
        result["message"] = "Auto-checkout completed successfully!"
        logger.info("Auto-checkout flow completed successfully")

        # Wait a bit to see the result
        time.sleep(3)
        take_screenshot(driver, "08_checkout_complete")

    except WebDriverException as e:
        logger.error(f"WebDriver error during auto-checkout: {e}")
        result["message"] = f"Browser automation error: {str(e)}"
        if driver:
            take_screenshot(driver, "error_webdriver")

    except Exception as e:
        logger.error(f"Unexpected error during auto-checkout: {e}", exc_info=True)
        result["message"] = f"Unexpected error: {str(e)}"
        if driver:
            take_screenshot(driver, "error_unexpected")

    finally:
        # Keep browser open for user to see/complete if needed
        if driver:
            logger.info("Browser will remain open for manual verification/completion")
            # Don't close driver automatically - let user close it
            # driver.quit()

    return result
