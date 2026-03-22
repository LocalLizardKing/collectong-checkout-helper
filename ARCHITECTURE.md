# Collectong Bot - Architecture Overview

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         User Interface (Tkinter)                 │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌─────────────────────────────────────────┐ │
│  │   Sidebar    │  │          Content Area                   │ │
│  │              │  │                                         │ │
│  │ • Dashboard  │  │  ┌─────────────────────────────────┐   │ │
│  │ • Products   │  │  │     DashboardFrame              │   │ │
│  │ • Settings   │  │  │  • Progress Tracking            │   │ │
│  │ • Logs       │  │  │  • Active Monitors              │   │ │
│  │              │  │  │  • Recent Activity              │   │ │
│  │ [+ Add]      │  │  └─────────────────────────────────┘   │ │
│  │ [☕ Donate]  │  │                                         │ │
│  └──────────────┘  │  ┌─────────────────────────────────┐   │ │
│                    │  │     ProductMonitors (Notebook)   │   │ │
│                    │  │  • Monitor Tab 1                │   │ │
│                    │  │  • Monitor Tab 2                │   │ │
│                    │  └─────────────────────────────────┘   │ │
│                    │                                         │ │
│                    │  ┌─────────────────────────────────┐   │ │
│                    │  │     SettingsFrame               │   │ │
│                    │  │  • Monitoring Settings          │   │ │
│                    │  │  • Auto-Checkout Settings       │   │ │
│                    │  │  • Alert Settings               │   │ │
│                    │  │  • CAPTCHA Settings             │   │ │
│                    │  └─────────────────────────────────┘   │ │
│                    └─────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Business Logic Layer                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌────────────────┐      ┌─────────────────┐                   │
│  │ Monitor Worker │──────▶│  Product API    │                   │
│  │   (Thread)     │      │  (Shopify)      │                   │
│  │                │      └─────────────────┘                   │
│  │ • Poll product │                                             │
│  │ • Check avail. │                                             │
│  │ • Notify GUI   │                                             │
│  └────────┬───────┘                                             │
│           │                                                      │
│           ▼ (on available)                                       │
│  ┌────────────────────────────────────────────────────────┐    │
│  │              Checkout Router                           │    │
│  │                                                        │    │
│  │  If auto_checkout == True:                            │    │
│  │    ┌──────────────────────────────────────┐           │    │
│  │    │     Auto-Checkout Module             │           │    │
│  │    │                                      │           │    │
│  │    │  1. Launch Chrome (Selenium)        │           │    │
│  │    │  2. Navigate to cart                │           │    │
│  │    │  3. Solve CAPTCHA (if needed)       │           │    │
│  │    │  4. Click PayPal button             │           │    │
│  │    │  5. Confirm payment                 │           │    │
│  │    │  6. Take screenshots                │           │    │
│  │    │  7. Return status                   │           │    │
│  │    │                                      │           │    │
│  │    │  ┌──────────────────────────┐       │           │    │
│  │    │  │   CAPTCHA Solver         │       │           │    │
│  │    │  │  • Detect CAPTCHA        │       │           │    │
│  │    │  │  • Manual pause          │       │           │    │
│  │    │  │  • 2Captcha API (future) │       │           │    │
│  │    │  │  • HuggingFace (future)  │       │           │    │
│  │    │  └──────────────────────────┘       │           │    │
│  │    └──────────────────────────────────────┘           │    │
│  │                                                        │    │
│  │  Else:                                                 │    │
│  │    • Open browser to cart URL                         │    │
│  │    • User completes manually                          │    │
│  └────────────────────────────────────────────────────────┘    │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Infrastructure Layer                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────────┐   │
│  │   Logger     │  │    Config    │  │  Notifications     │   │
│  │              │  │              │  │                    │   │
│  │ • File logs  │  │ • JSON load  │  │ • Desktop alerts   │   │
│  │ • Rotation   │  │ • .env vars  │  │ • Sound alerts     │   │
│  │ • Formatting │  │ • Validation │  │ • Browser open     │   │
│  └──────────────┘  └──────────────┘  └────────────────────┘   │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

## Component Responsibilities

### GUI Layer

#### `CollectongGUI` (Main Window)
- Window management and layout
- Sidebar navigation
- View switching (Dashboard/Products/Settings/Logs)
- Global state management (settings variables)
- Donation button handling

#### `DashboardFrame`
- Display checkout progress
- Show active monitors summary
- Log recent activity across all monitors
- Track elapsed time
- Update progress bar (0-100%)

#### `SettingsFrame`
- Render all configuration options
- Bind to global settings variables
- Organize settings by category

#### `MonitorTab`
- Per-product monitoring interface
- Start/stop controls
- Product-specific logging
- Worker thread management
- Status updates to dashboard

### Business Logic Layer

#### `monitor.py`
- Fetch product data from Shopify API
- Parse product JSON
- Check variant availability
- Retry logic with exponential backoff
- Rate limiting handling

#### `checkout.py`
- Checkout routing (auto vs manual)
- Build checkout URLs
- Coordinate with auto_checkout module
- Fallback handling
- Alert coordination

#### `auto_checkout.py`
- Selenium WebDriver initialization
- Browser automation orchestration
- PayPal button detection
- Payment confirmation
- Screenshot capture
- Error handling and recovery

#### `captcha_solver.py`
- CAPTCHA detection
- Manual solving (pause execution)
- API integration (2Captcha)
- Future ML model support

### Infrastructure Layer

#### `config.py`
- Load and merge configuration sources
- Validate configuration values
- Extract product handles from URLs
- Environment variable integration

#### `logger.py`
- Structured logging setup
- File rotation management
- Log level configuration
- Third-party library filtering

## Data Flow

### Monitoring Flow
```
User → GUI → MonitorTab → Worker Thread → monitor.py → Shopify API
                                              ↓
                        Product Available? ──Yes──▶ checkout.py
                                              │
                                             No
                                              │
                                              ▼
                                          Wait + Retry
```

### Auto-Checkout Flow
```
checkout.py → auto_checkout.py → Selenium WebDriver
                                        ↓
                                  Navigate to Cart
                                        ↓
                              Check for CAPTCHA?──Yes──▶ captcha_solver.py
                                        │                       │
                                       No                   Solved?
                                        │                       │
                                        ▼◀──────────────────────┘
                                  Click PayPal Button
                                        ↓
                              Switch to PayPal Window
                                        ↓
                                Confirm Payment
                                        ↓
                               Take Screenshot
                                        ↓
                              Return Status to GUI
```

### Configuration Flow
```
.env (optional) ─┐
                 ├──▶ config.py ──▶ Merged Config ──▶ GUI + Workers
config.json ─────┘
```

## Thread Model

### Main Thread (GUI)
- Tkinter event loop
- UI rendering and updates
- User input handling
- View switching

### Worker Threads (per product)
- Polling loop
- HTTP requests to Shopify
- Availability checking
- Callbacks to main thread via `root.after(0, ...)`

### Selenium Thread (auto-checkout)
- Browser automation
- DOM interaction
- Screenshot capture
- Runs in separate process

## State Management

### Global State (CollectongGUI)
- `interval_var`: Poll interval
- `qty_var`: Purchase quantity
- `timeout_var`: Request timeout
- `browser_var`: Auto-open browser
- `sound_var`: Sound alerts
- `auto_checkout_var`: Enable auto-checkout
- `captcha_enabled_var`: Enable CAPTCHA solving
- `captcha_solver_var`: Solver type

### Per-Monitor State (MonitorTab)
- `handle`: Product handle
- `status`: Current status
- `poll_count`: Number of polls
- `stop_event`: Thread control
- `worker_thread`: Thread reference
- `session`: HTTP session

### Dashboard State
- `current_product`: Active product
- `current_status`: Status string
- `start_time`: Monitoring start time
- `progress_value`: Progress percentage (0-100)

## Error Handling Strategy

### Graceful Degradation
1. Auto-checkout fails → Fall back to manual
2. 2Captcha unavailable → Fall back to manual CAPTCHA
3. Screenshot fails → Continue without screenshot
4. Specific selector fails → Try alternative selectors

### Error Propagation
1. Low-level errors logged to file
2. User-friendly messages shown in GUI
3. Screenshots captured on critical errors
4. Status updated in dashboard

### Recovery Mechanisms
- Retry with exponential backoff (API calls)
- Multiple selector fallbacks (Selenium)
- Thread-safe GUI updates
- Browser kept open for manual completion

## Security Considerations

### API Keys
- Never hardcoded in source
- Loaded from .env file
- .env excluded from git
- Example template provided

### Browser Automation
- Anti-detection measures (user agent, flags)
- No credential storage in code
- User must log into PayPal separately
- Screenshots stored locally only

### Configuration
- URL validation
- Integer/float bounds checking
- Enum validation for choice fields
- Safe defaults for all options

## Performance Characteristics

### Polling Efficiency
- Configurable interval (default: 500ms)
- Reuses HTTP session per monitor
- Exponential backoff on errors
- Rate limit detection and handling

### GUI Responsiveness
- All blocking operations in threads
- `root.after()` for thread-safe updates
- Minimal main thread work
- Async worker threads per product

### Resource Usage
- ~50MB RAM (base)
- +~100MB per Chrome instance (auto-checkout)
- Minimal CPU when idle
- Burst CPU during polling/automation

## Extensibility Points

### Adding New Payment Methods
Extend `auto_checkout.py`:
- Add new button selector lists
- Implement payment-specific flows
- Add to configuration options

### Adding CAPTCHA Solvers
Extend `captcha_solver.py`:
- Implement new `solve_captcha_*()` function
- Add to solver type enum
- Update configuration schema

### Adding New Views
Extend GUI:
- Create new Frame class
- Add to sidebar navigation
- Implement view-specific logic
- Add to view dictionary

### Adding New Alerts
Extend `checkout.py`:
- Implement new notification method
- Add configuration option
- Call in `_on_available()` handler
