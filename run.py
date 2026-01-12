#!/usr/bin/env python3
"""
Launcher script for Submerged Deflector Design Calculator
Run from project root: python run.py
"""

import sys
import os

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

# Launch main application
from submerged_deflector.main import main_menu

if __name__ == "__main__":
    main_menu()
