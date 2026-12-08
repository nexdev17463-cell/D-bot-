"""
keyboards.py
─────────────────────────────────────────────
All inline keyboards for the Velvet bot.

Native button colors via `style` field:
  Bot API 9.0 (February 9, 2026)
  python-telegram-bot v22.7+

  "primary" → blue
  "success" → green
  "danger"  → red

Random style is assigned per button on every call,
so each request gets a unique color combination.
─────────────────────────────────────────────
Branch: polish/velvet-ux-7f3a
"""

import random
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

_STYLES = ["primary", "success", "danger"]


def _s() -> str:
    return random.choice(_STYLES)


def _cb(label: str, data: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(label, callback_data=data, style=_s())


def _url(label: str, url: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(label, url=url, style=_s())


# ─────────────────────────────────────────────
#  KEYBOARDS
# ─────────────────────────────────────────────

def kbd_welcome() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            _cb("🔷  Pyrogram",   "pyrogram"),
            _cb("🔹  Telethon",   "telethon"),
        ],
        [
            _cb("📖  Help",       "help"),
            _cb("🛠  Developer",  "developer"),
        ],
    ])


def kbd_home_cancel() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        _cb("🏠  Home",    "home"),
        _cb("✕  Cancel",  "cancel_btn"),
    ]])


def kbd_home_only() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        _cb("🏠  New Session", "home"),
    ]])
