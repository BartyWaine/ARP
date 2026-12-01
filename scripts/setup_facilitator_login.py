"""Set a local facilitator login without committing credentials to Git."""
from getpass import getpass
from pathlib import Path
import secrets

ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = ROOT / ".env"

password = getpass("Choose a new facilitator password (minimum 12 characters): ")
if len(password) < 12:
    raise SystemExit("Password must be at least 12 characters.")
confirm = getpass("Confirm facilitator password: ")
if password != confirm:
    raise SystemExit("Passwords do not match.")

existing = {}
if ENV_FILE.exists():
    for raw in ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        existing[key.strip()] = value.strip().strip('"').strip("'")

existing["ARP_FACILITATOR_PASSWORD"] = password
existing.setdefault("ARP_SECRET_KEY", secrets.token_urlsafe(48))
lines = [
    "# Local secrets for STEM Myanmar. Never commit this file.",
    *[f"{key}={value}" for key, value in sorted(existing.items())],
]
ENV_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
try:
    ENV_FILE.chmod(0o600)
except OSError:
    pass
print("Facilitator password saved in the local .env file.")
print("Restart STEM Myanmar. Sign in at /login and choose the facilitator role.")
print("The password is not printed and is not stored in GitHub.")
