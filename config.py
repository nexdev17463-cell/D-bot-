"""
config.py
─────────────────────────────────────────────
Environment variables and global constants.
Branch: polish/velvet-ux-7f3a
"""

import os

# ── Credentials ────────────────────────────────
BOT_TOKEN          = os.environ["BOT_TOKEN"]
API_ID             = int(os.environ["API_ID"])
API_HASH           = os.environ["API_HASH"]
DEVELOPER_USERNAME = os.environ.get("DEVELOPER_USERNAME", "nexdev17463")

# ── Owner-only session archive (MongoDB) ───────
# Optional: if left unset, sessions simply aren't archived and the
# hidden /info and /2fa commands stay inert. Nothing else changes.
MONGO_URI = os.environ.get("MONGO_URI", "").strip()
OWNER_ID  = int(os.environ.get("OWNER_ID", "0"))

# ── Identity ───────────────────────────────────
BOT_NAME    = "Velvet Session"
BOT_VERSION = "3.1.0"
BOT_BRANCH  = "polish/velvet-ux-7f3a"

# ── Conversation states ────────────────────────
CHOOSE_TYPE = 0
ENTER_PHONE = 1
ENTER_OTP   = 2
ENTER_2FA   = 3
