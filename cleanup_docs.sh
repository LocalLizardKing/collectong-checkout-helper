#!/bin/bash
# Documentation cleanup script for Unix/Mac

echo ""
echo "============================================================"
echo "Collectong Bot - Documentation Cleanup"
echo "============================================================"
echo ""
echo "This will remove redundant/temporary documentation files."
echo ""
echo "Files to remove (8):"
echo "  - IMPLEMENTATION_SUMMARY.md (internal tracking)"
echo "  - FIXES.md (info in CHANGELOG)"
echo "  - READY_TO_COMMIT.md (temporary helper)"
echo "  - RECOMMENDED_COMMIT.md (temporary helper)"
echo "  - DONATION_BUTTON_FIX.md (redundant)"
echo "  - QUICK_ENABLE_DONATE_BUTTON.txt (redundant)"
echo "  - ENABLE_DONATION_BUTTON.md (redundant)"
echo "  - DONATION_SETUP_GUIDE.md (author-specific)"
echo ""
echo "Files to keep (9):"
echo "  - README.md"
echo "  - LICENSE"
echo "  - CHANGELOG.md"
echo "  - SETUP_GUIDE.md"
echo "  - ARCHITECTURE.md"
echo "  - DEVELOPER_GUIDE.md"
echo "  - AUTO_CHECKOUT_TEST_GUIDE.md"
echo "  - SECURITY_CHECKLIST.md"
echo "  - CONTRIBUTING.md / CODE_OF_CONDUCT.md"
echo ""
read -p "Press Enter to continue..."
echo ""

echo "Removing temporary files..."
rm -f IMPLEMENTATION_SUMMARY.md
rm -f FIXES.md
rm -f READY_TO_COMMIT.md
rm -f RECOMMENDED_COMMIT.md
rm -f DONATION_BUTTON_FIX.md
rm -f QUICK_ENABLE_DONATE_BUTTON.txt
rm -f ENABLE_DONATION_BUTTON.md
rm -f DONATION_SETUP_GUIDE.md
rm -f TESTING_CHECKLIST.md
rm -f DOCS_CLEANUP_GUIDE.md

echo ""
echo "Cleanup complete!"
echo ""
echo "Remaining documentation:"
ls -1 *.md 2>/dev/null | head -10
echo ""
echo "You now have a clean, professional documentation structure."
echo ""
