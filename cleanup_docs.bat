@echo off
REM Documentation cleanup script for Windows

echo.
echo ============================================================
echo Collectong Bot - Documentation Cleanup
echo ============================================================
echo.
echo This will remove redundant/temporary documentation files.
echo.
echo Files to remove (8):
echo   - IMPLEMENTATION_SUMMARY.md (internal tracking)
echo   - FIXES.md (info in CHANGELOG)
echo   - READY_TO_COMMIT.md (temporary helper)
echo   - RECOMMENDED_COMMIT.md (temporary helper)
echo   - DONATION_BUTTON_FIX.md (redundant)
echo   - QUICK_ENABLE_DONATE_BUTTON.txt (redundant)
echo   - ENABLE_DONATION_BUTTON.md (redundant)
echo   - DONATION_SETUP_GUIDE.md (author-specific)
echo.
echo Files to keep (9):
echo   - README.md
echo   - LICENSE
echo   - CHANGELOG.md
echo   - SETUP_GUIDE.md
echo   - ARCHITECTURE.md
echo   - DEVELOPER_GUIDE.md
echo   - AUTO_CHECKOUT_TEST_GUIDE.md
echo   - SECURITY_CHECKLIST.md
echo   - CONTRIBUTING.md / CODE_OF_CONDUCT.md
echo.
pause
echo.

echo Removing temporary files...
del /F IMPLEMENTATION_SUMMARY.md 2>nul
del /F FIXES.md 2>nul
del /F READY_TO_COMMIT.md 2>nul
del /F RECOMMENDED_COMMIT.md 2>nul
del /F DONATION_BUTTON_FIX.md 2>nul
del /F QUICK_ENABLE_DONATE_BUTTON.txt 2>nul
del /F ENABLE_DONATION_BUTTON.md 2>nul
del /F DONATION_SETUP_GUIDE.md 2>nul
del /F TESTING_CHECKLIST.md 2>nul
del /F DOCS_CLEANUP_GUIDE.md 2>nul

echo.
echo Cleanup complete!
echo.
echo Remaining documentation:
dir /B *.md 2>nul
echo.
echo You now have a clean, professional documentation structure.
echo.
pause
