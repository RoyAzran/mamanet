"""
Mamanet Analytics - Utilities Package
"""

from pathlib import Path

# Get project root
PROJECT_ROOT = Path(__file__).parent.parent.parent.absolute()
DATA_DIR = PROJECT_ROOT / "data"
WEIGHTS_DIR = PROJECT_ROOT / "weights"
