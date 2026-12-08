"""
design.py
─────────────────────────────────────────────
All Rich Message HTML templates.

Telegram's sendRichMessage server-side HTML parser renders:
  <h1>              → RichBlockSectionHeading (large)
  <h2>              → RichBlockSectionHeading (medium)
  <h3>              → RichBlockSectionHeading (small)
  <ul><li>          → RichBlockList (bullet)
  <ol><li>          → RichBlockList (numbered)
  <table>           → RichBlockTable
  <blockquote>      → RichBlockBlockquote
  <details>         → RichBlockDetails (expandable)
    <summary>       → expandable section title
  <b>               → RichText bold
  <i>               → RichText italic
  <code>            → RichText code
  <pre>             → RichBlockPreformatted
  <a href="">       → RichText link

All templates are reusable functions or constants.
─────────────────────────────────────────────
Branch: polish/velvet-ux-7f3a
"""

from config import BOT_NAME, BOT_VERSION, DEVELOPER_USERNAME

# ── Shared divider (renders as RichBlockDivider) ─
DIV = "<hr>"


# ─────────────────────────────────────────────
#  WELCOME SCREEN
# ─────────────────────────────────────────────

WELCOME = f"""
<h1>⬡ {BOT_NAME}</h1>
<p><i>Secure · Fast · Open Source</i></p>
{DIV}
<ul>
  <li>Generate <b>Pyrogram</b> or <b>Telethon</b> string sessions</li>
  <li>Your credentials are <b>never stored</b></li>
  <li>Fully ephemeral — session ends after generation</li>
</ul>
{DIV}
<p>✦ <b>Select a session library to begin:</b></p>
<blockquote>Use /cancel at any time to abort</blockquote>
""".strip()


# ─────────────────────────────────────────────
#  HELP SCREEN
# ─────────────────────────────────────────────

HELP = f"""
<h1>📖 Help & Usage</h1>
<p><i>Everything you need to know</i></p>
{DIV}

<h2>⚡ What is a String Session?</h2>
<p>A compact credential string that lets userbot frameworks authenticate as your Telegram account without needing your password repeatedly.</p>

<h2>🔷 Pyrogram</h2>
<p>Use with <code>pyrogram</code> based userbots.</p>
<pre>from pyrogram import Client</pre>

<h2>🔹 Telethon</h2>
<p>Use with <code>telethon</code> based userbots.</p>
<pre>from telethon import TelegramClient</pre>

{DIV}
<h2>🛡 Security</h2>
<ul>
  <li>This bot does <b>not</b> log or store your data</li>
  <li>Never share your session string publicly</li>
  <li>Revoke at: Settings → Privacy → Devices</li>
</ul>

{DIV}
<h2>✶ Commands</h2>
<table>
  <tr><td><code>/start</code></td><td>Generate a new session</td></tr>
  <tr><td><code>/help</code></td><td>This guide</td></tr>
  <tr><td><code>/cancel</code></td><td>Abort current session</td></tr>
</table>
""".strip()


# ─────────────────────────────────────────────
#  DEVELOPER SCREEN
# ─────────────────────────────────────────────

DEVELOPER = f"""
<h1>🛠 Developer</h1>
<p><i>About this project</i></p>
{DIV}

<table>
  <tr><td><b>Name</b></td><td>{BOT_NAME}</td></tr>
  <tr><td><b>Version</b></td><td><code>v{BOT_VERSION}</code></td></tr>
  <tr><td><b>Branch</b></td><td><code>polish/velvet-ux-7f3a</code></td></tr>
  <tr><td><b>Stack</b></td><td>Python · PTB 22 · Pyrogram · Telethon</td></tr>
  <tr><td><b>Hosting</b></td><td>GitHub Actions</td></tr>
</table>

{DIV}
<h2>👤 Author</h2>
<p><a href="https://t.me/{DEVELOPER_USERNAME}">@{DEVELOPER_USERNAME}</a></p>

<details>
  <summary>✶ About this bot</summary>
  <p>Open source session generator. No logging, no storage, fully ephemeral. Built for the Telegram developer community.</p>
</details>

<blockquote>Found a bug? Contact the developer above.</blockquote>
""".strip()


# ─────────────────────────────────────────────
#  FLOW SCREENS
# ─────────────────────────────────────────────

def screen_choose_type(stype: str) -> str:
    icon  = "🔷" if stype == "pyrogram" else "🔹"
    label = stype.capitalize()
    return f"""
<h1>📱 Enter Phone Number</h1>
{DIV}
<p>{icon} Library: <b>{label}</b></p>

<p>Send your phone number with country code:</p>
<table>
  <tr><td>India</td><td><code>+917xxxxxxxxx</code></td></tr>
  <tr><td>USA</td><td><code>+14155552671</code></td></tr>
  <tr><td>UK</td><td><code>+447911123456</code></td></tr>
</table>

<blockquote>Your number is used only to send a one-time code</blockquote>
""".strip()


def screen_sending_draft(phone: str) -> str:
    """Live draft shown while OTP is being dispatched."""
    return f"""
<h2>⟳ Sending OTP…</h2>
<p>Dispatching code to <code>{phone}</code></p>
<p><i>This takes a moment…</i></p>
""".strip()


def screen_otp_sent(phone: str) -> str:
    return f"""
<h1>🗝 Enter OTP</h1>
{DIV}
<p>✅ Code sent to <code>{phone}</code></p>

<p>Enter the code you received:</p>
<table>
  <tr><td>Spaced</td><td><code>1 2 3 4 5</code></td></tr>
  <tr><td>Compact</td><td><code>12345</code></td></tr>
</table>

<blockquote>⚠️ Code expires in ~2 minutes</blockquote>
""".strip()


SCREEN_2FA = f"""
<h1>🔐 2FA Required</h1>
{DIV}
<p>Two-factor authentication is enabled on this account.</p>

<p>Send your <b>2FA password</b> now:</p>

<details>
  <summary>💡 Where to find your 2FA password?</summary>
  <p>It's the cloud password you set in Telegram Settings → Privacy and Security → Two-Step Verification.</p>
</details>

<blockquote>Your password is used only for this session and is never stored.</blockquote>
""".strip()


SCREEN_CANCELLED = f"""
<h1>✕ Session Cancelled</h1>
{DIV}
<p>Your session has been discarded. No data was stored.</p>
<p>Use /start to begin a new one.</p>
""".strip()


def screen_success(stype: str, session_string: str) -> str:
    icon  = "🔷" if stype == "pyrogram" else "🔹"
    label = stype.capitalize()
    return f"""
<h1>✅ Session Generated</h1>
<p><i>Copy and store it safely</i></p>
{DIV}
<p>{icon} <b>{label} String Session</b></p>

<pre>{session_string}</pre>

{DIV}
<h2>⚠️ Security Reminders</h2>
<ul>
  <li>Never share this string publicly</li>
  <li>Treat it like your account password</li>
  <li>Revoke at: Settings → Privacy → Devices</li>
</ul>

<blockquote>✦ Session generation complete — stay safe.</blockquote>
""".strip()


def screen_error(err: Exception) -> str:
    return f"""
<h1>❌ Error</h1>
<p><i>Something went wrong</i></p>
{DIV}
<pre>{err}</pre>
<p>Use /start to try again.</p>
""".strip()


SCREEN_WRONG_OTP = f"""
<h1>❌ Wrong Code</h1>
{DIV}
<p>The OTP you entered is incorrect.</p>
<p>Use /start to retry.</p>
""".strip()

SCREEN_EXPIRED_OTP = f"""
<h1>⚠️ Code Expired</h1>
{DIV}
<p>The OTP has expired. Use /start to get a fresh one.</p>
""".strip()

SCREEN_WRONG_2FA = f"""
<h1>❌ Wrong Password</h1>
{DIV}
<p>Incorrect 2FA password. Use /start to retry.</p>
""".strip()
