"""CAPTCHA detection and solving capabilities."""

import logging
import os
import time

from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException

logger = logging.getLogger(__name__)


def detect_captcha(driver) -> bool:
    """
    Detect if a CAPTCHA is present on the page.

    Args:
        driver: Selenium WebDriver

    Returns:
        True if CAPTCHA detected, False otherwise
    """
    # Common CAPTCHA selectors
    captcha_indicators = [
        "iframe[src*='recaptcha']",
        "iframe[src*='hcaptcha']",
        ".g-recaptcha",
        ".h-captcha",
        "#captcha",
        "[class*='captcha']",
        "img[alt*='CAPTCHA']",
        "img[alt*='captcha']",
    ]

    for selector in captcha_indicators:
        try:
            elements = driver.find_elements(By.CSS_SELECTOR, selector)
            if elements:
                logger.info(f"CAPTCHA detected using selector: {selector}")
                return True
        except Exception:
            continue

    # Check page source for CAPTCHA-related text
    page_source = driver.page_source.lower()
    if "recaptcha" in page_source or "hcaptcha" in page_source or "captcha" in page_source:
        logger.info("CAPTCHA indicators found in page source")
        return True

    return False


def solve_captcha_manual(driver, timeout: int = 300) -> bool:
    """
    Pause execution and wait for user to manually solve CAPTCHA.

    Args:
        driver: Selenium WebDriver
        timeout: Maximum seconds to wait (default: 5 minutes)

    Returns:
        True if CAPTCHA appears to be solved, False if timeout
    """
    logger.info("Manual CAPTCHA solving mode - waiting for user to complete CAPTCHA")
    print("\n" + "="*60)
    print("⚠️  CAPTCHA DETECTED - MANUAL INTERVENTION REQUIRED")
    print("="*60)
    print("Please solve the CAPTCHA in the browser window.")
    print("The script will automatically continue once solved.")
    print(f"Timeout: {timeout} seconds")
    print("="*60 + "\n")

    start_time = time.time()

    while time.time() - start_time < timeout:
        # Check if CAPTCHA is still present
        if not detect_captcha(driver):
            logger.info("CAPTCHA appears to be solved!")
            time.sleep(2)  # Wait a bit for page to process
            return True

        time.sleep(2)  # Check every 2 seconds

    logger.error("Timeout waiting for manual CAPTCHA solution")
    return False


def solve_captcha_2captcha(driver) -> bool:
    """
    Solve CAPTCHA using 2Captcha API service.

    Args:
        driver: Selenium WebDriver

    Returns:
        True if solved, False otherwise

    Note:
        This is a placeholder for future 2Captcha integration.
        Requires TWOCAPTCHA_API_KEY environment variable.
    """
    api_key = os.getenv("TWOCAPTCHA_API_KEY")

    if not api_key:
        logger.error("2Captcha API key not found in environment variables")
        logger.info("Falling back to manual CAPTCHA solving")
        return solve_captcha_manual(driver)

    # TODO: Implement 2Captcha API integration
    # For now, fall back to manual solving
    logger.warning("2Captcha integration not yet implemented - falling back to manual mode")
    return solve_captcha_manual(driver)


def solve_captcha_huggingface(driver) -> bool:
    """
    Solve CAPTCHA using Hugging Face image recognition models.

    Args:
        driver: Selenium WebDriver

    Returns:
        True if solved, False otherwise

    Note:
        This is a placeholder for future ML-based CAPTCHA solving.
        Would use models like Xenova/vit-gpt2-image-captioning.
    """
    # TODO: Implement Hugging Face model integration
    # For now, fall back to manual solving
    logger.warning("Hugging Face CAPTCHA solving not yet implemented - falling back to manual mode")
    return solve_captcha_manual(driver)


def solve_captcha(driver, captcha_type: str = "auto") -> bool:
    """
    Main CAPTCHA solving function with multiple strategies.

    Args:
        driver: Selenium WebDriver
        captcha_type: Solving strategy - 'auto', 'manual', '2captcha', 'huggingface'

    Returns:
        True if no CAPTCHA or solved successfully, False if failed
    """
    # First, check if CAPTCHA is actually present
    if not detect_captcha(driver):
        logger.debug("No CAPTCHA detected on page")
        return True

    logger.info(f"CAPTCHA detected - using solver type: {captcha_type}")

    # Route to appropriate solver
    if captcha_type == "manual":
        return solve_captcha_manual(driver)

    elif captcha_type == "2captcha":
        return solve_captcha_2captcha(driver)

    elif captcha_type == "huggingface":
        return solve_captcha_huggingface(driver)

    elif captcha_type == "auto":
        # Auto mode: Try 2Captcha first, then fall back to manual
        api_key = os.getenv("TWOCAPTCHA_API_KEY")
        if api_key:
            logger.info("Auto mode: Attempting 2Captcha solver")
            return solve_captcha_2captcha(driver)
        else:
            logger.info("Auto mode: No API key found, using manual solver")
            return solve_captcha_manual(driver)

    else:
        logger.error(f"Unknown CAPTCHA solver type: {captcha_type}")
        return solve_captcha_manual(driver)
