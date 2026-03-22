#!/usr/bin/env python3
"""Quick launcher for Collectong Bot."""

import sys
from pathlib import Path

# Add the project to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Import and run the GUI
from Collectong_Bot.src.gui import main

if __name__ == "__main__":
    main()
