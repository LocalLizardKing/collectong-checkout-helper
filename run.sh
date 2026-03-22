#!/bin/bash
# Quick launcher for Collectong Bot (macOS/Linux)

echo "Starting Collectong Bot..."
python3 run.py

if [ $? -ne 0 ]; then
    echo ""
    echo "Error: Failed to start the bot"
    echo ""
    echo "Possible solutions:"
    echo "1. Make sure Python is installed: python3 --version"
    echo "2. Install dependencies: pip3 install -r Collectong_Bot/requirements.txt"
    echo "3. Check config.json exists in Collectong_Bot folder"
    echo ""
fi
