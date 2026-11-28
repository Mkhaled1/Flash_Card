import sys
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parent / "Flash_card_app" / "web_app" / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from run import app
