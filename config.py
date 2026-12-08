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

# ── Identity ───────────────────────────────────
BOT_NAME    = "Velvet Session"
BOT_VERSION = "3.1.0"
BOT_BRANCH  = "polish/velvet-ux-7f3a"

# ── Conversation states ────────────────────────
CHOOSE_TYPE = 0
ENTER_PHONE = 1
ENTER_OTP   = 2
ENTER_2FA   = 3
