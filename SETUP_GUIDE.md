# Collectong Bot - Complete Setup Guide

This guide will walk you through setting up the Collectong Bot from scratch, even if you've never used Python before.

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Step 1: Install Python](#step-1-install-python)
3. [Step 2: Download the Bot](#step-2-download-the-bot)
4. [Step 3: Install Dependencies](#step-3-install-dependencies)
5. [Step 4: Configure the Bot](#step-4-configure-the-bot)
6. [Step 5: First Run](#step-5-first-run)
7. [Step 6: Enable Auto-Checkout (Optional)](#step-6-enable-auto-checkout-optional)
8. [Troubleshooting](#troubleshooting)

---

## Prerequisites

Before you begin, you'll need:
- A computer running Windows, macOS, or Linux
- Internet connection
- Google Chrome browser (for auto-checkout feature)
- A PayPal account (for checkout)

---

## Step 1: Install Python

### Windows

1. **Download Python**
   - Go to [python.org/downloads](https://www.python.org/downloads/)
   - Click "Download Python 3.11.x" (or newer)
   - Run the downloaded installer

2. **Important: Check "Add Python to PATH"**
   - ⚠️ At the bottom of the installer, **CHECK** "Add Python 3.11 to PATH"
   - This is crucial for the bot to work!

3. **Complete Installation**
   - Click "Install Now"
   - Wait for installation to complete
   - Click "Close"

4. **Verify Installation**
   - Press `Win + R`
   - Type `cmd` and press Enter
   - Type `python --version` and press Enter
   - You should see: `Python 3.11.x`

### macOS

1. **Download Python**
   - Go to [python.org/downloads](https://www.python.org/downloads/)
   - Download the macOS installer
   - Open the downloaded `.pkg` file

2. **Install Python**
   - Follow the installation wizard
   - Accept defaults

3. **Verify Installation**
   - Open Terminal (Cmd + Space, type "Terminal")
   - Type `python3 --version`
   - You should see: `Python 3.11.x`

### Linux

Most Linux distributions come with Python. If not:

```bash
sudo apt update
sudo apt install python3 python3-pip
```

---

## Step 2: Download the Bot

### Option A: Download as ZIP (Easiest)

1. Go to the GitHub repository
2. Click the green "Code" button
3. Click "Download ZIP"
4. Extract the ZIP file to a folder (e.g., `C:\Users\YourName\collectong-bot\`)

### Option B: Clone with Git

If you have Git installed:

```bash
git clone https://github.com/yourusername/collectong-checkout-helper.git
cd collectong-checkout-helper
```

---

## Step 3: Install Dependencies

Dependencies are the Python packages the bot needs to run.

### Windows

1. **Open Command Prompt in the bot folder**
   - Open File Explorer
   - Navigate to the `collectong-checkout-helper` folder
   - Click in the address bar
   - Type `cmd` and press Enter

2. **Install dependencies**
   ```cmd
   pip install -r Collectong_Bot\requirements.txt
   ```

3. **Wait for installation**
   - This may take 1-5 minutes
   - You'll see packages being downloaded and installed

### macOS/Linux

1. **Open Terminal**
2. **Navigate to the bot folder**
   ```bash
   cd /path/to/collectong-checkout-helper
   ```

3. **Install dependencies**
   ```bash
   pip3 install -r Collectong_Bot/requirements.txt
   ```

---

## Step 4: Configure the Bot

### Basic Configuration

1. **Open the config file**
   - Navigate to `collectong-checkout-helper/Collectong_Bot/`
   - Open `config.json` in a text editor (Notepad, VS Code, etc.)

2. **Set your product URL**
   ```json
   {
     "product_url": "https://collectong.com/products/YOUR-ITEM-HERE",
     "poll_interval_ms": 500,
     "quantity": 1,
     "open_browser": true,
     "sound_alert": true,
     "auto_checkout": false,
     "auto_checkout_timeout": 30,
     "captcha_enabled": false,
     "captcha_solver_type": "manual",
     "donation_url": "",
     "headless_browser": false
   }
   ```

3. **Replace the product URL**
   - Find the product you want on collectong.com
   - Copy the full URL (e.g., `https://collectong.com/products/limited-edition-item`)
   - Paste it into `config.json` as the `product_url` value

4. **Adjust settings (optional)**
   - `poll_interval_ms`: How often to check (500ms = twice per second)
   - `quantity`: Number of items to buy
   - `open_browser`: Automatically open browser when available
   - `sound_alert`: Play sound when available

5. **Save the file**

### Advanced: Environment Variables (Optional)

For API keys and sensitive data:

1. **Create a `.env` file**
   - Copy `.env.example` to `.env` in the project root
   - Open `.env` in a text editor

2. **Add your API keys (if using)**
   ```
   TWOCAPTCHA_API_KEY=your_key_here
   DONATION_URL=https://paypal.me/yourname
   ```

3. **Save the file**

---

## Step 5: First Run

### Launch the Bot

**Windows:**
```cmd
python -m Collectong_Bot.src.gui
```

**macOS/Linux:**
```bash
python3 -m Collectong_Bot.src.gui
```

### What You'll See

1. **The GUI opens** with a modern interface
2. **Dashboard** shows on the right
3. **Sidebar** on the left with navigation

### Test the Bot

1. **Click "Products"** in the sidebar
2. **Verify the URL** is correct in Product Monitor #1
3. **Click "Start"** to begin monitoring
4. **Watch the log** for poll updates

Example log output:
```
[14:30:15] Started - polling 'pet-protector-oc' every 500ms
[14:30:15] Poll #1 - not available yet
[14:30:16] Poll #2 - not available yet
```

### When Product Becomes Available

The bot will:
1. ✅ Show "AVAILABLE!" in the log
2. 🔔 Play a sound (if enabled)
3. 📢 Show a desktop notification
4. 🌐 Open the checkout URL in your browser (if enabled)
5. ⏸️ Stop monitoring

### Complete Checkout Manually

1. The browser will open to the cart page
2. Click "Checkout" or "PayPal"
3. Log into PayPal
4. Complete payment

---

## Step 6: Enable Auto-Checkout (Optional)

⚠️ **Warning**: Test with low-value items first!

### Prerequisites

1. **Google Chrome must be installed**
2. **Log into PayPal in Chrome**
   - Open Chrome
   - Go to paypal.com
   - Log in and save your credentials

### Enable Auto-Checkout

1. **Click "Settings"** in the sidebar
2. **Check "Enable auto-checkout"**
3. **Adjust timeout** (default: 30 seconds)
4. **Optionally check "Run browser in headless mode"** (invisible browser)

OR edit `config.json`:
```json
{
  "auto_checkout": true,
  "auto_checkout_timeout": 30,
  "headless_browser": false
}
```

### How Auto-Checkout Works

When a product becomes available:

1. ✅ Bot opens Chrome to the cart
2. ✅ Clicks the PayPal button
3. ✅ Switches to PayPal window/iframe
4. ✅ Clicks "Confirm" or "Continue"
5. ✅ Screenshots saved to `Collectong_Bot/screenshots/`

### Monitor the Process

- Watch the browser automation
- Check the dashboard for progress
- View screenshots in the screenshots folder
- Read logs for detailed steps

### If Auto-Checkout Fails

The bot will:
- Log the error
- Take a screenshot
- Fall back to manual mode
- Open the browser for you to complete manually

---

## Troubleshooting

### "Python is not recognized"

**Problem**: Python not in PATH

**Solution**:
- Reinstall Python
- Check "Add Python to PATH" during installation
- OR manually add Python to PATH (search online for instructions)

### "No module named 'selenium'"

**Problem**: Dependencies not installed

**Solution**:
```cmd
pip install -r Collectong_Bot\requirements.txt
```

### "ChromeDriver not found"

**Problem**: ChromeDriver not auto-installed

**Solution**:
- Make sure Chrome is installed
- Uninstall and reinstall selenium:
  ```cmd
  pip uninstall selenium webdriver-manager
  pip install selenium>=4.15.0 webdriver-manager>=4.0.0
  ```

### "Could not find PayPal button"

**Problem**: Website layout changed or button not detected

**Solution**:
- Check screenshots in `Collectong_Bot/screenshots/`
- Verify you're logged into PayPal in Chrome
- Try manual mode instead
- Update the bot selectors (advanced)

### "Config file not found"

**Problem**: Running from wrong directory

**Solution**:
- Navigate to `collectong-checkout-helper` folder first
- Then run: `python -m Collectong_Bot.src.gui`

### Auto-Checkout Gets Stuck

**Problem**: CAPTCHA or unexpected page layout

**Solution**:
- Enable CAPTCHA solving in settings
- Use manual mode: `"captcha_solver_type": "manual"`
- The bot will pause and wait for you to solve

### Desktop Notifications Not Showing

**Windows**:
- Open Settings → System → Notifications
- Enable notifications for Python

**macOS**:
- System Preferences → Notifications
- Find Terminal or Python
- Enable notifications

**Linux**:
```bash
sudo apt install libnotify-bin
```

### Bot Polls Too Fast / Rate Limited

**Problem**: Getting errors from too many requests

**Solution**:
- Increase `poll_interval_ms` in config.json
- Try 1000ms (1 second) or higher:
  ```json
  "poll_interval_ms": 1000
  ```

---

## Tips & Best Practices

### Monitoring Multiple Products

1. Click "Products" in sidebar
2. Click "+ Add Product" button
3. Enter second product URL
4. Click "Start"
5. Both monitors run independently

### Optimizing Poll Speed

- **500ms**: Very aggressive, risk of rate limiting
- **1000ms**: Balanced, recommended for most users
- **2000ms**: Conservative, less strain on server

### Testing Before Launch

1. Start with a product that's already available
2. Verify the bot detects it
3. Test auto-checkout with a low-value item
4. Check screenshots to see what happened

### Viewing Logs

- Click "Logs" in sidebar to see application logs
- OR open `Collectong_Bot/logs/bot.log` in a text editor
- Logs are rotated automatically (max 10MB each)

---

## Advanced Configuration

### Using 2Captcha API

1. Sign up at [2captcha.com](https://2captcha.com)
2. Add funds to your account
3. Get your API key
4. Create `.env` file:
   ```
   TWOCAPTCHA_API_KEY=your_api_key_here
   ```
5. Update config.json:
   ```json
   "captcha_enabled": true,
   "captcha_solver_type": "2captcha"
   ```

### Headless Mode

Run browser invisibly (no window):

```json
"headless_browser": true
```

**Warning**: Harder to debug if something goes wrong

### Custom Donation Link

Add your donation link to show a "Donate" button:

```json
"donation_url": "https://paypal.me/yourname"
```

OR in `.env`:
```
DONATION_URL=https://paypal.me/yourname
```

---

## Getting Help

1. **Check the logs** first: `Collectong_Bot/logs/bot.log`
2. **Review screenshots**: `Collectong_Bot/screenshots/`
3. **Search GitHub issues** for similar problems
4. **Open a new issue** with:
   - Your operating system
   - Python version (`python --version`)
   - Error message
   - Relevant log excerpts
   - Screenshots (if applicable)

---

## Next Steps

Now that you're set up:

1. ✅ Monitor your first product
2. ✅ Test manual checkout
3. ✅ Try auto-checkout with a test item
4. ✅ Configure settings to your preference
5. ✅ Set up multiple product monitors

**Good luck and happy collecting! 🎉**
