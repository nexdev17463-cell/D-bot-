"""
keyboards.py
─────────────────────────────────────────────
All inline keyboards for the Velvet bot.

Uses the `style` field introduced in Telegram Bot API 9.0
(February 9, 2026) and supported in python-telegram-bot v22.7+.

style values:
  "primary"  → blue   (Telegram default accent)
  "success"  → green
  "danger"   → red

Random style is assigned per button on every keyboard build,
so each user interaction gets a fresh color combination.
─────────────────────────────────────────────
Branch: polish/velvet-ux-7f3a
"""

import random
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

# ── Color pool ─────────────────────────────────
STYLES = ["primary", "success", "danger"]


def _style() -> str:
    """Return a random button style on every call."""
    return random.choice(STYLES)


def _btn(label: str, callback: str) -> InlineKeyboardButton:
    """Single-callback button with a random color style."""
    return InlineKeyboardButton(label, callback_data=callback, style=_style())


def _url_btn(label: str, url: str) -> InlineKeyboardButton:
    """URL button with a random color style."""
    return InlineKeyboardButton(label, url=url, style=_style())


# ─────────────────────────────────────────────
#  KEYBOARD BUILDERS
# ─────────────────────────────────────────────

def kbd_welcome() -> InlineKeyboardMarkup:
    """
    /start screen:
    [🔷 Pyrogram] [🔹 Telethon]
    [📖 Help    ] [🛠 Developer]
    """
    return InlineKeyboardMarkup([
        [
            _btn("🔷  Pyrogram",   "pyrogram"),
            _btn("🔹  Telethon",   "telethon"),
        ],
        [
            _btn("📖  Help",       "help"),
            _btn("🛠  Developer",  "developer"),
        ],
    ])


def kbd_home_cancel() -> InlineKeyboardMarkup:
    """
    Mid-flow navigation:
    [🏠 Home] [✕ Cancel]
    """
    return InlineKeyboardMarkup([[
        _btn("🏠  Home",   "home"),
        _btn("✕  Cancel", "cancel_btn"),
    ]])


def kbd_home_only() -> InlineKeyboardMarkup:
    """
    After terminal screens (success, error, help, developer):
    [🏠 Home]
    """
    return InlineKeyboardMarkup([[
        _btn("🏠  New Session", "home"),
    ]])
