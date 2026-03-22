# Changelog

All notable changes to Collectong Bot will be documented in this file.

## [2.0.0] - 2025-03-21

### Added
- **Automated Checkout**: Full PayPal auto-checkout with Selenium WebDriver
  - Automatic cart navigation
  - PayPal button detection and clicking
  - Payment confirmation automation
  - Screenshot capture for debugging
  - Graceful fallback to manual mode on errors

- **Dashboard UI**: New main dashboard view
  - Real-time checkout progress tracking
  - Active monitors summary
  - Recent activity log
  - Elapsed time display
  - Progress bar with status indicators

- **Sidebar Navigation**: Redesigned UI layout
  - Left sidebar with navigation buttons
  - Dashboard, Products, Settings, and Logs views
  - Multi-product monitor support in dedicated tab view
  - Modern, clean interface

- **CAPTCHA Handling**: Optional CAPTCHA solving capabilities
  - Manual mode (default) - pauses for user input
  - 2Captcha API integration (optional)
  - Extensible for future ML-based solving

- **Enhanced Configuration**:
  - Auto-checkout settings (enable/disable, timeout)
  - CAPTCHA solver options
  - Headless browser mode
  - Donation URL configuration
  - Environment variable support via .env file

- **Logging System**:
  - Structured logging to files
  - Log rotation (max 10MB, 5 backups)
  - Separate GUI and application logs
  - Debug-level logging for troubleshooting

- **Documentation**:
  - Comprehensive README with features and usage
  - SETUP_GUIDE with step-by-step instructions for beginners
  - Screenshots and troubleshooting sections
  - API key configuration guide

### Changed
- **UI/UX Overhaul**: Replaced tab-based navigation with sidebar layout
- **Checkout Flow**: Unified checkout function with auto/manual routing
- **Configuration**: Expanded config.json with new options
- **Dependencies**: Added selenium, webdriver-manager, python-dotenv, pillow

### Fixed
- Improved error handling throughout application
- Better fallback mechanisms for failed automation
- More robust product URL parsing

## [1.0.0] - 2024-02-06

### Added
- Initial release
- Product availability monitoring
- Multi-product tab support
- Desktop notifications
- Sound alerts
- Manual browser opening on availability
- Configurable poll intervals
- Shopify API integration

