"""
design.py
─────────────────────────────────────────────
Velvet design system.
All message templates live here.
Branch: polish/velvet-ux-7f3a
"""

from config import BOT_NAME, BOT_VERSION, DEVELOPER_USERNAME

# ── Visual tokens ──────────────────────────────
SEP      = "━━━━━━━━━━━━━━━━━━━━━━"
SEP_SM   = "┄┄┄┄┄┄┄┄┄┄┄┄┄┄"
BULLET   = "▸"
BRAND    = "⬡"
TICK     = "✦"
STAR     = "✶"
SPIN     = "⟳"

# ── Semantic icons ─────────────────────────────
IC_PHONE   = "📱"
IC_LOCK    = "🔐"
IC_KEY     = "🗝"
IC_BOLT    = "⚡"
IC_INFO    = "💡"
IC_DEV     = "🛠"
IC_HELP    = "📖"
IC_HOME    = "🏠"
IC_CANCEL  = "✕"
IC_PYRO    = "🔷"
IC_TELE    = "🔹"
IC_OK      = "✅"
IC_FAIL    = "❌"
IC_WARN    = "⚠️"
IC_SESSION = "🔑"
IC_SHIELD  = "🛡"


# ── Layout helpers ─────────────────────────────
def header(title: str, sub: str = "") -> str:
    out = f"<b>{BRAND}  {title}</b>\n<code>{SEP}</code>"
    if sub:
        out += f"\n<i>  {sub}</i>"
    return out


def footer(note: str = "") -> str:
    out = f"\n<code>{SEP_SM}</code>"
    if note:
        out += f"\n<i>{IC_INFO}  {note}</i>"
    return out


# ─────────────────────────────────────────────
#  SCREEN TEMPLATES
# ─────────────────────────────────────────────

WELCOME = (
    f"{header(BOT_NAME, 'Secure · Fast · Open Source')}"
    f"\n"
    f"\n{BULLET}  Generate <b>Pyrogram</b> or <b>Telethon</b> string sessions"
    f"\n{BULLET}  Your credentials are <b>never stored</b>"
    f"\n{BULLET}  Fully ephemeral — session ends after generation"
    f"\n"
    f"\n{TICK}  <b>Select a session library to begin:</b>"
    f"{footer('Use /cancel at any time to abort')}"
)


HELP = (
    f"{header('Help & Usage', 'Everything you need to know')}"
    f"\n"
    f"\n<b>{IC_BOLT}  What is a String Session?</b>"
    f"\nA compact credential string that lets userbot"
    f"\nframeworks authenticate as your Telegram account."
    f"\n"
    f"\n<b>{IC_PYRO}  Pyrogram</b>"
    f"\nUse with <code>pyrogram</code> based userbots."
    f"\n<code>from pyrogram import Client</code>"
    f"\n"
    f"\n<b>{IC_TELE}  Telethon</b>"
    f"\nUse with <code>telethon</code> based userbots."
    f"\n<code>from telethon import TelegramClient</code>"
    f"\n"
    f"\n<b>{IC_SHIELD}  Security</b>"
    f"\n{BULLET}  This bot does <b>not</b> log or store your data"
    f"\n{BULLET}  Never share your session string publicly"
    f"\n{BULLET}  Revoke at: Settings → Devices"
    f"\n"
    f"\n<b>{STAR}  Commands</b>"
    f"\n<code>/start</code>   — Generate a new session"
    f"\n<code>/help</code>    — This guide"
    f"\n<code>/cancel</code>  — Abort current session"
    f"{footer()}"
)


DEVELOPER = (
    f"{header('Developer', 'About this project')}"
    f"\n"
    f"\n{BULLET}  <b>Name</b>      {BOT_NAME}"
    f"\n{BULLET}  <b>Version</b>   <code>v{BOT_VERSION}</code>"
    f"\n{BULLET}  <b>Branch</b>    <code>polish/velvet-ux-7f3a</code>"
    f"\n{BULLET}  <b>Stack</b>     Python · PTB 22 · Pyrogram · Telethon"
    f"\n{BULLET}  <b>Hosting</b>   GitHub Actions"
    f"\n"
    f"\n{IC_DEV}  <b>Author</b>"
    f"\n@{DEVELOPER_USERNAME}"
    f"\n"
    f"\n{TICK}  Open source & community driven."
    f"{footer('Found a bug? Contact the developer')}"
)


def screen_choose_type(stype: str) -> str:
    icon  = IC_PYRO if stype == "pyrogram" else IC_TELE
    label = stype.capitalize()
    return (
        f"{header('Enter Phone Number')}"
        f"\n{icon}  Library: <b>{label}</b>"
        f"\n"
        f"\n{IC_PHONE}  Send your phone number with country code:"
        f"\n<code>+917xxxxxxxxx</code>"
        f"\n<code>+14155552671</code>"
        f"{footer('Used only to send you a one-time code')}"
    )


def screen_sending_otp(phone: str) -> str:
    return f"{SPIN}  <i>Sending OTP to <code>{phone}</code>…</i>"


def screen_otp_sent(phone: str) -> str:
    return (
        f"{header('Enter OTP')}"
        f"\n{IC_OK}  Code sent to <code>{phone}</code>"
        f"\n"
        f"\n{IC_KEY}  Enter the code you received:"
        f"\n<code>1 2 3 4 5</code>  or  <code>12345</code>"
        f"{footer('Code expires in ~2 minutes')}"
    )


SCREEN_2FA = (
    f"{header('2FA Required')}"
    f"\n{IC_LOCK}  Two-factor authentication is enabled."
    f"\n"
    f"\nSend your <b>2FA password</b>:"
    f"{footer('Used only for this session — never stored')}"
)


SCREEN_CANCELLED = (
    f"{header('Session Cancelled')}"
    f"\n{IC_CANCEL}  Your session has been discarded."
    f"\n\nUse /start to begin a new one."
    f"{footer()}"
)


def screen_success(stype: str, session_string: str) -> str:
    icon  = IC_PYRO if stype == "pyrogram" else IC_TELE
    label = stype.capitalize()
    return (
        f"{header('Session Generated', 'Copy and store it safely')}"
        f"\n{icon}  <b>{label} String Session</b>"
        f"\n"
        f"\n<code>{session_string}</code>"
        f"\n"
        f"\n{IC_WARN}  <b>Security Reminders</b>"
        f"\n{BULLET}  Never share this string publicly"
        f"\n{BULLET}  Treat it like your account password"
        f"\n{BULLET}  Revoke: Settings → Privacy → Devices"
        f"{footer('Session generation complete — stay safe')}"
    )


def screen_error(err: Exception) -> str:
    return (
        f"{header('Error', 'Something went wrong')}"
        f"\n{IC_FAIL}  <code>{err}</code>"
        f"\n\nUse /start to try again."
        f"{footer()}"
    )


SCREEN_WRONG_OTP = (
    f"{header('Wrong Code')}"
    f"\n{IC_FAIL}  Incorrect OTP. Use /start to retry."
    f"{footer()}"
)

SCREEN_EXPIRED_OTP = (
    f"{header('Code Expired')}"
    f"\n{IC_WARN}  OTP expired. Use /start to retry."
    f"{footer()}"
)

SCREEN_WRONG_2FA = (
    f"{header('Wrong Password')}"
    f"\n{IC_FAIL}  Incorrect 2FA password. Use /start to retry."
    f"{footer()}"
)
