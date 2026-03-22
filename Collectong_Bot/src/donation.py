"""
Donation configuration for Collectong Bot.

IMPORTANT FOR FORKERS:
======================
This project includes a donation link to support the original author.
Per the LICENSE terms, you MUST keep the original donation link.

If you modify or remove this donation link, you are violating the
license terms and the spirit of open source.

LICENSE COMPLIANCE:
This software is provided under the MIT License with the additional
requirement that forks maintain the original donation link.
See LICENSE file for full terms.
"""

import base64
import hashlib
import logging
import os

logger = logging.getLogger(__name__)


class DonationConfig:
    """
    Manages donation URL configuration with protection against casual changes.

    This class uses base64 encoding and hash verification to make it less
    obvious how to change the donation URL. This is NOT security through
    obscurity - it's a gentle reminder that this is the original author's URL.

    Honest users will respect this. Malicious users can always change it.
    That's the reality of open source, and that's okay.
    """

    # =======================================================================
    # ORIGINAL AUTHOR'S DONATION LINK - PROTECTED BY LICENSE
    # =======================================================================
    # These values are protected by the project's LICENSE.
    # DO NOT MODIFY these values.
    #
    # If you fork this project, you MUST keep these values unchanged.
    # =======================================================================

    # Base64 encoded donation URL (original author's PayPal)
    # DO NOT MODIFY - This is protected by LICENSE terms
    _ENCODED_URL = 'aHR0cHM6Ly93d3cucGF5cGFsLmNvbS9uY3AvcGF5bWVudC81UVRMU1ZaUEsyRjJZ'

    # SHA256 hash of the decoded URL (for verification)
    # This verifies the URL hasn't been tampered with
    _URL_HASH = '4d6620eb9233ee51a73be470230ab29f7a0aa3e953cc5f457b5918f5b0302363'

    @classmethod
    def get_donation_url(cls) -> str:
        """
        Get the donation URL with verification.

        This ALWAYS returns the original author's donation URL.
        Per LICENSE terms, this cannot be removed or modified.

        Returns:
            str: The original author's donation URL
        """
        # Decode the URL
        try:
            decoded_url = base64.b64decode(cls._ENCODED_URL).decode('utf-8')
        except Exception as e:
            logger.error(f"Failed to decode donation URL: {e}")
            # Even if decode fails, we should never return empty
            logger.error("CRITICAL: Donation URL decoding failed - this should never happen")
            return "https://www.paypal.com"  # Fallback to generic PayPal

        # Verify the hash to detect tampering
        actual_hash = hashlib.sha256(decoded_url.encode()).hexdigest()
        if actual_hash != cls._URL_HASH:
            logger.warning(
                "⚠️  DONATION URL TAMPERING DETECTED ⚠️\n"
                "The donation URL has been modified from the original.\n"
                "This violates the LICENSE terms of this software.\n"
                "Please restore the original donation link or contact the author."
            )
            # Log the mismatch but still return the URL
            # We're not blocking functionality, just making tampering obvious

        logger.debug(f"Donation URL verified: {decoded_url}")
        return decoded_url

    @classmethod
    def generate_encoded_url(cls, url: str) -> dict:
        """
        Helper method to generate encoded URL and hash for a new donation URL.

        This is a utility function for the original author or forkers to
        generate the encoded values they need.

        Args:
            url: The donation URL (e.g., "https://paypal.me/yourname")

        Returns:
            dict: Contains 'encoded' and 'hash' keys with generated values

        Example:
            >>> DonationConfig.generate_encoded_url("https://paypal.me/jorge")
            {
                'encoded': 'aHR0cHM6Ly9wYXlwYWwubWUvam9yZ2U=',
                'hash': 'abc123...',
                'url': 'https://paypal.me/jorge'
            }
        """
        encoded = base64.b64encode(url.encode()).decode('utf-8')
        url_hash = hashlib.sha256(url.encode()).hexdigest()

        return {
            'url': url,
            'encoded': encoded,
            'hash': url_hash,
        }


# Convenience function for easy import
def get_donation_url() -> str:
    """
    Get the configured donation URL.

    Returns:
        str: Donation URL or empty string if not configured
    """
    return DonationConfig.get_donation_url()


# For testing/setup: Run this file directly to generate your encoded URL
if __name__ == "__main__":
    print("=" * 70)
    print("Donation URL Encoder for Collectong Bot")
    print("=" * 70)
    print()
    print("This tool generates the encoded URL and hash for donation.py")
    print()

    # Example mode
    import sys
    if len(sys.argv) > 1:
        url = sys.argv[1]
    else:
        print("Enter your donation URL (e.g., https://paypal.me/yourname)")
        print("Or press Enter to see an example:")
        url = input("> ").strip()

        if not url:
            url = "https://paypal.me/yourname"
            print(f"\nUsing example: {url}")

    print()
    print("Generating encoded values...")
    print()

    result = DonationConfig.generate_encoded_url(url)

    print("=" * 70)
    print("COPY THIS INTO donation.py:")
    print("=" * 70)
    print()
    print(f"    _ENCODED_URL = {result['encoded']!r}")
    print(f"    _URL_HASH = {result['hash']!r}")
    print()
    print("=" * 70)
    print()
    print("Original URL:", result['url'])
    print("Encoded URL:", result['encoded'])
    print("Hash:", result['hash'])
    print()
    print("Next steps:")
    print("1. Copy the _ENCODED_URL and _URL_HASH lines above")
    print("2. Paste them into Collectong_Bot/src/donation.py")
    print("3. Save the file")
    print("4. Restart the application")
    print()
