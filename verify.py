#!/usr/bin/env python3
"""Verification script to check if Collectong Bot is properly set up."""

import sys
from pathlib import Path

print("=" * 60)
print("Collectong Bot - Setup Verification")
print("=" * 60)
print()

# Track issues
issues = []
warnings = []

# 1. Python Version
print("[1/8] Checking Python version...")
version = sys.version_info
if version.major == 3 and version.minor >= 11:
    print(f"    [OK] Python {version.major}.{version.minor}.{version.micro}")
else:
    print(f"    [FAIL] Python {version.major}.{version.minor}.{version.micro}")
    issues.append(f"Python 3.11+ required, found {version.major}.{version.minor}")
print()

# 2. Dependencies
print("[2/8] Checking required dependencies...")
required_packages = {
    "requests": "requests",
    "plyer": "plyer",
    "selenium": "selenium",
    "webdriver_manager": "webdriver-manager",
    "dotenv": "python-dotenv",
    "PIL": "pillow",
}

for module_name, package_name in required_packages.items():
    try:
        __import__(module_name)
        print(f"    [OK] {package_name}")
    except ImportError:
        print(f"    [FAIL] {package_name}")
        issues.append(f"Missing package: {package_name}")
print()

# 3. Project Structure
print("[3/8] Checking project structure...")
required_files = [
    "Collectong_Bot/config.json",
    "Collectong_Bot/src/gui.py",
    "Collectong_Bot/src/config.py",
    "Collectong_Bot/src/monitor.py",
    "Collectong_Bot/src/checkout.py",
    "Collectong_Bot/src/auto_checkout.py",
    "Collectong_Bot/src/captcha_solver.py",
    "Collectong_Bot/src/logger.py",
]

project_root = Path(__file__).parent
for file_path in required_files:
    full_path = project_root / file_path
    if full_path.exists():
        print(f"    [OK] {file_path}")
    else:
        print(f"    [FAIL] {file_path}")
        issues.append(f"Missing file: {file_path}")
print()

# 4. Configuration
print("[4/8] Checking configuration...")
try:
    sys.path.insert(0, str(project_root))
    from Collectong_Bot.src.config import load_config

    cfg = load_config()
    print(f"    [OK] config.json loaded")

    if cfg.get("product_url"):
        print(f"    [OK] Product URL configured")
    else:
        print(f"    [WARN] Product URL not set")
        warnings.append("Product URL is empty in config.json")

except FileNotFoundError as e:
    print(f"    [FAIL] config.json not found")
    issues.append("config.json missing or invalid")
except Exception as e:
    print(f"    [FAIL] Error loading config: {e}")
    issues.append(f"Config error: {e}")
print()

# 5. Module Imports
print("[5/8] Checking module imports...")
try:
    from Collectong_Bot.src import gui, config, monitor, checkout
    print("    [OK] Core modules import successfully")

    from Collectong_Bot.src import auto_checkout, captcha_solver, logger
    print("    [OK] Feature modules import successfully")
except ImportError as e:
    print(f"    [FAIL] Import error: {e}")
    issues.append(f"Module import failed: {e}")
print()

# 6. Chrome Browser
print("[6/8] Checking for Chrome browser (for auto-checkout)...")
try:
    import shutil
    chrome_paths = [
        "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
        "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/usr/bin/google-chrome",
        "/usr/bin/chromium-browser",
    ]

    chrome_found = False
    for path in chrome_paths:
        if Path(path).exists():
            print(f"    [OK] Chrome found at {path}")
            chrome_found = True
            break

    if not chrome_found:
        chrome_cmd = shutil.which("chrome") or shutil.which("google-chrome") or shutil.which("chromium")
        if chrome_cmd:
            print(f"    [OK] Chrome found in PATH: {chrome_cmd}")
            chrome_found = True

    if not chrome_found:
        print("    [WARN] Chrome not detected")
        warnings.append("Chrome browser not found - required for auto-checkout")

except Exception as e:
    print(f"    [WARN] Could not check for Chrome: {e}")
    warnings.append("Unable to verify Chrome installation")
print()

# 7. Optional: .env file
print("[7/8] Checking optional .env file...")
env_file = project_root / ".env"
if env_file.exists():
    print("    [OK] .env file exists")

    # Check for API keys
    with open(env_file, 'r') as f:
        content = f.read()
        if "TWOCAPTCHA_API_KEY" in content and "your_key_here" not in content:
            print("    [OK] 2Captcha API key configured")
        else:
            print("    [WARN] 2Captcha API key not configured (optional)")
else:
    print("    [WARN] .env file not found (optional)")
    print("      Create from .env.example if you want to use API keys")
print()

# 8. Directories
print("[8/8] Checking output directories...")
logs_dir = project_root / "Collectong_Bot" / "logs"
screenshots_dir = project_root / "Collectong_Bot" / "screenshots"

print(f"    [INFO] Logs will be saved to: {logs_dir}")
print(f"    [INFO] Screenshots will be saved to: {screenshots_dir}")
print()

# Summary
print("=" * 60)
print("VERIFICATION SUMMARY")
print("=" * 60)
print()

if not issues:
    print("[OK] All required components are present!")
    print()

    if warnings:
        print(f"[WARN] {len(warnings)} warning(s):")
        for warning in warnings:
            print(f"  - {warning}")
        print()

    print("You can now run the bot:")
    print("  python run.py")
    print()
    print("Or:")
    print("  python -m Collectong_Bot.src.gui")
    print()

    sys.exit(0)
else:
    print(f"[FAIL] {len(issues)} issue(s) found:")
    for issue in issues:
        print(f"  - {issue}")
    print()

    if warnings:
        print(f"[WARN] {len(warnings)} warning(s):")
        for warning in warnings:
            print(f"  - {warning}")
        print()

    print("Please fix the issues above before running the bot.")
    print()
    print("To install missing dependencies:")
    print("  pip install -r Collectong_Bot/requirements.txt")
    print()

    sys.exit(1)
