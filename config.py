"""Central runtime configuration for the offline STEM portal."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
HOST = os.environ.get("ARP_HOST", "127.0.0.1")
PORT = int(os.environ.get("ARP_PORT", "5001"))
DB_PATH = Path(os.environ.get("ARP_DB_PATH", str(BASE_DIR / "data-layer" / "arp.db"))).resolve()
KOLIBRI_URL = os.environ.get("KOLIBRI_URL", "http://127.0.0.1:8080")
MODE = os.environ.get("ARP_MODE", "development")
SECRET_KEY = os.environ.get("ARP_SECRET_KEY")
