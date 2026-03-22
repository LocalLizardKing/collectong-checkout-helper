# Collectong Bot - Automated Checkout Helper

![Python Version](https://img.shields.io/badge/python-3.11%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Version](https://img.shields.io/badge/version-2.0.0-orange)
![Status](https://img.shields.io/badge/status-active-success)
![Platform](https://img.shields.io/badge/platform-windows%20%7C%20macos%20%7C%20linux-lightgrey)

A powerful desktop application for monitoring product availability on collectong.com and automating the checkout process. Perfect for securing limited-edition items before they sell out!

> ⭐ **If this bot helped you secure a limited edition item, please star this repository!** ⭐

## ✨ Features

### Core Features
- **Real-time Product Monitoring**: Continuously polls product pages to detect availability
- **Multi-Product Support**: Monitor multiple products simultaneously with independent tabs
- **Desktop Notifications**: Get instant alerts when products become available
- **Sound Alerts**: Audio notifications to catch your attention

### NEW: Advanced Features
- **🤖 Automated PayPal Checkout**: Automatically complete checkout with one click
  - Navigates to cart
  - Clicks PayPal button
  - Confirms payment (if logged in)
  - Falls back to manual mode on errors

- **📊 Live Dashboard**: Track checkout progress in real-time
  - Current product status
  - Progress indicators
  - Active monitors overview
  - Recent activity log

- **🧩 CAPTCHA Solving**: Optional CAPTCHA handling
  - Manual mode: Pauses for user input
  - 2Captcha API integration (optional)
  - Extensible for future ML models

- **🎨 Modern UI**: Redesigned interface with sidebar navigation
  - Dashboard view
  - Product monitors
  - Settings panel
  - Application logs

- **☕ Donation Support**: Optional donation button (configurable)

## 🚀 Quick Start

### Prerequisites
- Python 3.11 or higher
- Google Chrome browser (for auto-checkout)

### Installation

1. **Clone or download this repository**
   ```bash
   git clone https://github.com/yourusername/collectong-checkout-helper.git
   cd collectong-checkout-helper
   ```

2. **Install dependencies**
   ```bash
   pip install -r Collectong_Bot/requirements.txt
   ```

3. **Configure the application**
   - Copy `.env.example` to `.env` (optional, for API keys)
   - Edit `Collectong_Bot/config.json` with your settings

4. **Run the application**
   ```bash
   python -m Collectong_Bot.src.gui
   ```

For detailed setup instructions, see [SETUP_GUIDE.md](SETUP_GUIDE.md)

---

## 📸 Screenshots

> **Note:** Screenshots coming soon! Run the app to see the modern UI in action.

**Main Dashboard:**
![Dashboard](docs/screenshots/dashboard.png)
*Real-time monitoring with live progress tracking*

**Settings Panel:**
![Settings](docs/screenshots/settings.png)
*Easy configuration of all features*

---

## 📖 Usage

### Basic Workflow

1. **Launch the application**
   - Run `python -m Collectong_Bot.src.gui`
   - The GUI will open with a dashboard view

2. **Add a product to monitor**
   - Click "Products" in the sidebar
   - Enter the product URL (e.g., `https://collectong.com/products/item-name`)
   - Click "Start" to begin monitoring

3. **Wait for availability**
   - The bot will continuously check the product
   - You'll see poll updates in the log
   - Dashboard shows live progress

4. **Automatic checkout (if enabled)**
   - When available, the bot will automatically open checkout
   - Click PayPal button and confirm payment
   - OR complete manually if auto-checkout is disabled

### Configuration Options

Edit `Collectong_Bot/config.json`:

```json
{
  "product_url": "https://collectong.com/products/your-item",
  "poll_interval_ms": 500,           // How often to check (milliseconds)
  "quantity": 1,                     // Number of items to purchase
  "open_browser": true,              // Auto-open browser when available
  "sound_alert": true,               // Play sound on availability
  "auto_checkout": false,            // Enable automated checkout
  "auto_checkout_timeout": 30,       // Max seconds for auto-checkout
  "captcha_enabled": false,          // Enable CAPTCHA solving
  "captcha_solver_type": "manual",   // "manual", "2captcha", or "auto"
  "donation_url": "",                // Your donation link (shows ☕ button)
  "headless_browser": false          // Run browser invisibly
}
```

**Note:** The ☕ Donate button appears in the GUI when you set `donation_url`. See `ENABLE_DONATION_BUTTON.md` for details.

### Auto-Checkout Setup

1. **Enable auto-checkout** in Settings or `config.json`:
   ```json
   "auto_checkout": true
   ```

2. **Make sure you're logged into PayPal** in Chrome
   - Open Chrome manually
   - Go to paypal.com and log in
   - Save your login

3. **Test with a low-value item first!**

4. **Monitor the automation**
   - Browser will open automatically
   - Watch it click through checkout
   - Screenshots saved to `Collectong_Bot/screenshots/`

### CAPTCHA Solving

If CAPTCHAs appear during checkout:

**Manual Mode** (default):
- Script pauses when CAPTCHA detected
- Solve it manually in the browser
- Script automatically continues

**2Captcha API** (optional):
1. Sign up at [2captcha.com](https://2captcha.com)
2. Add API key to `.env`:
   ```
   TWOCAPTCHA_API_KEY=your_api_key_here
   ```
3. Set in config:
   ```json
   "captcha_solver_type": "2captcha"
   ```

## 📁 Project Structure

```
collectong-checkout-helper/
├── Collectong_Bot/
│   ├── src/
│   │   ├── gui.py              # Main GUI application
│   │   ├── monitor.py          # Product availability monitoring
│   │   ├── checkout.py         # Checkout logic
│   │   ├── auto_checkout.py    # Selenium automation
│   │   ├── captcha_solver.py   # CAPTCHA handling
│   │   ├── config.py           # Configuration management
│   │   └── logger.py           # Logging setup
│   ├── config.json             # User configuration
│   ├── requirements.txt        # Python dependencies
│   ├── logs/                   # Application logs
│   └── screenshots/            # Auto-checkout screenshots
├── .env                        # Environment variables (API keys)
├── .gitignore
├── README.md
└── SETUP_GUIDE.md             # Detailed setup instructions
```

## ⚙️ Dependencies

- **requests**: HTTP requests for API polling
- **plyer**: Desktop notifications
- **selenium**: Browser automation for auto-checkout
- **webdriver-manager**: Automatic ChromeDriver management
- **python-dotenv**: Environment variable management
- **pillow**: Screenshot and image processing

All dependencies are automatically installed via `pip install -r requirements.txt`

## 🔍 Troubleshooting

### Auto-checkout not working?
- Make sure Chrome is installed
- Log into PayPal in Chrome first
- Check `Collectong_Bot/logs/bot.log` for errors
- Review screenshots in `Collectong_Bot/screenshots/`

### ChromeDriver errors?
- Delete any existing `chromedriver.exe`
- Uninstall and reinstall selenium: `pip uninstall selenium && pip install selenium>=4.15.0`

### Product not detecting as available?
- Verify the product URL is correct
- Check if the product uses variant selectors
- Increase poll interval to avoid rate limiting

### Desktop notifications not showing?
- Windows: Check notification settings
- macOS: Grant terminal notification permissions
- Linux: Install `notify-send`

## 🤝 Contributing

Contributions are welcome! We'd love your help improving the bot.

**See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.**

**Areas for improvement:**
- Additional CAPTCHA solving methods
- Support for other payment methods (Stripe, Apple Pay)
- Mobile app version
- Analytics dashboard
- Additional test coverage

**Good first issues:**
- Documentation improvements
- Bug fixes
- UI enhancements

---

## 📚 Documentation

- **[Setup Guide](SETUP_GUIDE.md)** - Complete installation instructions
- **[Architecture](ARCHITECTURE.md)** - System design and components
- **[Developer Guide](DEVELOPER_GUIDE.md)** - Contributing guidelines
- **[Testing Guide](AUTO_CHECKOUT_TEST_GUIDE.md)** - Safe testing procedures
- **[Security Checklist](SECURITY_CHECKLIST.md)** - Pre-commit security audit
- **[Changelog](CHANGELOG.md)** - Version history

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

**Additional Terms:**
- If you fork this project, either keep the original donation link or remove it entirely
- Redirecting donations to yourself is prohibited
- See LICENSE for full terms

---

## ⚠️ Disclaimer

This tool is for personal use only. Use responsibly and ethically.

**Important:**
- Automated purchasing may violate website terms of service
- You use this software at your own risk
- You are solely responsible for your actions
- The authors are not responsible for any consequences
- Always review and comply with applicable terms of service and laws

**Ethical use only:** This is meant to help genuine collectors, not scalpers or bulk resellers.

---

## 💝 Support This Project

If this bot helped you secure a limited-edition item:

- ⭐ **Star this repository** - It helps others find it!
- 🐛 **Report bugs** - Help improve the bot for everyone
- 💡 **Suggest features** - Share your ideas
- 📢 **Share with friends** - Spread the word

**Built with assistance from [Claude](https://claude.ai) for rapid development.**

---

## 🙏 Acknowledgments

- Thanks to all contributors and users
- Inspired by the sneaker bot community
- Built with modern Python tools and best practices
- Special thanks to the open source community

---

**Happy collecting! 🎉**

*Remember: Use this tool responsibly and ethically. Respect the community and fellow collectors.*
