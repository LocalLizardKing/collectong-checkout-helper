# Auto-Checkout Testing Guide

## Safe Testing Strategy

### Prerequisites
1. **Log into PayPal in Chrome**
   - Open Chrome
   - Go to https://paypal.com
   - Log in and save credentials
   - Close Chrome

2. **Find a Test Product**
   - Use a low-value item (under $5)
   - OR use an item that's sold out (won't complete)
   - OR be ready to cancel at PayPal confirmation

---

## Method 1: Dry Run (No Purchase Risk)

Test the automation without actually buying:

1. **Configure for testing:**
   ```json
   // Collectong_Bot/config.json
   {
     "product_url": "https://collectong.com/products/pet-protector-oc",
     "auto_checkout": true,
     "auto_checkout_timeout": 30,
     "headless_browser": false,  // Watch it work!
     "captcha_enabled": false
   }
   ```

2. **Launch the bot:**
   ```bash
   python run.py
   ```

3. **Start monitoring:**
   - Click "Products" in sidebar
   - Click "Start"
   - Wait for product to become available (or manually trigger)

4. **What to watch:**
   - Browser opens automatically
   - Navigates to cart
   - Clicks PayPal button
   - Switches to PayPal window
   - Clicks "Continue" or "Confirm"
   - **YOU CANCEL** before final payment

5. **Check results:**
   - Screenshots in `Collectong_Bot/screenshots/`
   - Logs in `Collectong_Bot/logs/bot.log`

---

## Method 2: Manual Trigger (Full Control)

Force the checkout flow manually:

1. **Add item to cart manually:**
   - Go to collectong.com
   - Add any item to cart
   - Go to cart page: `https://collectong.com/cart`

2. **Get the variant ID:**
   - Open browser console (F12)
   - Type: `Shopify.Checkout` or check page source
   - Find variant ID (usually a long number like 43956789012345)

3. **Test auto-checkout directly:**
   ```python
   # Create test script: test_checkout.py
   from Collectong_Bot.src.auto_checkout import auto_checkout_flow

   config = {
       "auto_checkout_timeout": 30,
       "captcha_enabled": False,
       "headless_browser": False,
   }

   # Replace with real variant ID
   result = auto_checkout_flow(
       variant_id=43956789012345,  # Your test product variant
       quantity=1,
       config=config
   )

   print(f"Success: {result['success']}")
   print(f"Message: {result['message']}")
   print(f"Screenshots: {result['screenshots']}")
   ```

   Run: `python test_checkout.py`

---

## Method 3: Live Test with Real Product

**⚠️ WARNING: This may actually purchase the item!**

Only do this if you're willing to buy the product.

1. **Choose a product you actually want**
2. **Monitor until available**
3. **Let auto-checkout complete**
4. **Verify the purchase**

---

## What to Check During Testing

### ✅ Browser Automation
- [ ] Chrome opens automatically
- [ ] Navigates to correct cart URL
- [ ] Product appears in cart
- [ ] PayPal button is found and clicked
- [ ] PayPal window/popup opens

### ✅ PayPal Flow
- [ ] Switches to PayPal window correctly
- [ ] PayPal login page or confirmation page shows
- [ ] "Continue" or "Confirm" button is clicked
- [ ] No errors in browser console

### ✅ Error Handling
- [ ] If button not found, logs error clearly
- [ ] Screenshots captured at each step
- [ ] Falls back to manual mode if automation fails
- [ ] Browser stays open for manual completion

### ✅ Dashboard Updates
- [ ] Status changes to "Checking Out"
- [ ] Progress bar updates
- [ ] Activity log shows auto-checkout messages
- [ ] Final status shows "Complete" or "Error"

---

## Debugging Failed Tests

### Problem: PayPal button not found

**Check screenshots:**
```bash
cd Collectong_Bot/screenshots
# Look at 01_cart_loaded.png
# Is the PayPal button visible?
```

**Solution:** The selectors may need updating. Check `auto_checkout.py` line 106 for selector list.

### Problem: Stuck at PayPal window

**Check screenshots:**
```bash
# Look at 04_paypal_popup.png or 04_paypal_iframe.png
# Did it switch to PayPal correctly?
```

**Solution:** PayPal may have changed layout. Check selectors in `confirm_paypal_checkout()`.

### Problem: CAPTCHA appears

**Solution:**
1. Set `"captcha_enabled": true` in config
2. Set `"captcha_solver_type": "manual"`
3. Solve manually when prompted

---

## Understanding the Screenshots

After auto-checkout runs, check these files:

| Screenshot | What It Shows | What to Look For |
|------------|---------------|------------------|
| `01_cart_loaded.png` | Initial cart page | Product in cart, PayPal button visible |
| `02_before_paypal_click.png` | Before clicking PayPal | Button highlighted/visible |
| `03_after_paypal_click.png` | After clicking PayPal | PayPal starting to load |
| `04_paypal_popup.png` | PayPal window | PayPal login or confirmation |
| `05_paypal_loaded.png` | PayPal fully loaded | Confirmation page ready |
| `06_before_confirm_click.png` | Before confirm | Confirm button visible |
| `07_after_confirm_click.png` | After confirm | Processing or complete |
| `08_checkout_complete.png` | Final state | Success or error page |

### Error Screenshots
- `error_checkout_timeout.png` - Page didn't load
- `error_no_paypal_button.png` - Couldn't find PayPal button
- `error_webdriver.png` - Browser automation error

---

## Test Scenarios

### Scenario 1: Happy Path
1. Product becomes available
2. Auto-checkout starts
3. Browser opens, clicks PayPal
4. PayPal confirms payment
5. **Result: Purchase complete** ✅

### Scenario 2: PayPal Not Logged In
1. Product becomes available
2. Auto-checkout starts
3. PayPal asks for login
4. Bot can't proceed (no credentials)
5. **Result: Browser stays open for manual login** ⚠️

### Scenario 3: CAPTCHA Appears
1. Product becomes available
2. Auto-checkout starts
3. CAPTCHA detected
4. Bot pauses (if manual mode)
5. **Result: Solve manually, bot continues** ⚠️

### Scenario 4: Button Not Found
1. Product becomes available
2. Auto-checkout starts
3. PayPal button selector doesn't match
4. Bot can't find button
5. **Result: Falls back to manual checkout** ❌

---

## Tips for Successful Testing

1. **Use non-headless mode first** (`"headless_browser": false`)
   - You can see what's happening
   - Easier to debug

2. **Check logs in real-time:**
   ```bash
   tail -f Collectong_Bot/logs/bot.log
   ```

3. **Test during off-peak hours**
   - Less risk of rate limiting
   - Slower monitoring is fine for testing

4. **Have PayPal open in another tab**
   - Verify you're logged in
   - Check account balance before test

5. **Start with sold-out items**
   - Won't complete purchase
   - Can test full flow safely

---

## After Testing

### If Successful ✅
- Auto-checkout is ready for real use!
- Consider enabling headless mode for faster execution
- Keep screenshots enabled for debugging

### If Failed ❌
1. Check logs: `Collectong_Bot/logs/bot.log`
2. Review screenshots to see where it failed
3. Update selectors in `auto_checkout.py` if needed
4. Try manual mode as fallback

### Share Results
If you find bugs or improvements:
1. Note which step failed
2. Include relevant screenshots
3. Share log excerpts
4. Describe your setup (OS, Chrome version, etc.)

---

## Safety Checklist

Before using auto-checkout for real:

- [ ] Tested with low-value item or sold-out product
- [ ] Verified PayPal login works in Chrome
- [ ] Checked screenshots show correct flow
- [ ] Reviewed logs show no errors
- [ ] Confirmed fallback to manual works
- [ ] Understand you can cancel at PayPal
- [ ] Ready to complete purchase manually if needed

**Remember: The browser stays open so you can always take over manually!**
