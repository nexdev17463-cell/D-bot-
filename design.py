"""
design.py
─────────────────────────────────────────────
All Rich Message HTML templates.

Every bot message contains a native <table> block
with proper columns and rows as per Telegram Bot API 10.1.

Telegram server renders:
  <table bordered striped> → RichBlockTable (native)
  <tr><th>               → header row
  <tr><td>               → data row
  <td align valign
      colspan rowspan>   → cell attributes
  <h1>…<h6>             → section headings
  <blockquote>           → blockquote block
  <details><summary>     → expandable section
  <ul><li>               → bullet list
  <pre>                  → preformatted block
  <b><i><code>           → inline rich text
  <mark>                 → highlighted inline text
  <hr>                   → divider block

Table cell rule: inline content only — no nested blocks inside <td>.
─────────────────────────────────────────────
Branch: polish/velvet-ux-7f3a
"""

import html as _html

from config import BOT_NAME, BOT_VERSION, DEVELOPER_USERNAME

DIV = "<hr>"


# ─────────────────────────────────────────────
#  WELCOME
# ─────────────────────────────────────────────

WELCOME = f"""
<h1>⬡ {BOT_NAME}</h1>
<p><i>Secure · Fast · Open Source · v{BOT_VERSION}</i></p>
{DIV}

<table bordered striped>
  <tr>
    <th>Library</th>
    <th>Framework</th>
    <th>Use Case</th>
  </tr>
  <tr>
    <td>🔷 <b>Pyrogram</b></td>
    <td><code>pyrogram</code></td>
    <td>Modern MTProto userbots</td>
  </tr>
  <tr>
    <td>🔹 <b>Telethon</b></td>
    <td><code>telethon</code></td>
    <td>Async MTProto userbots</td>
  </tr>
</table>

{DIV}

<table bordered>
  <tr>
    <th>✦</th>
    <th>Feature</th>
  </tr>
  <tr>
    <td>🛡</td>
    <td>Credentials are <b>never stored</b></td>
  </tr>
  <tr>
    <td>⚡</td>
    <td>Fully ephemeral session</td>
  </tr>
  <tr>
    <td>🔐</td>
    <td>2FA supported</td>
  </tr>
</table>

{DIV}
<blockquote>Select a library using the buttons below. Use /cancel at any time to abort.</blockquote>
""".strip()


# ─────────────────────────────────────────────
#  HELP
# ─────────────────────────────────────────────

HELP = f"""
<h1>📖 Help & Usage</h1>
{DIV}

<h2>⚡ What is a String Session?</h2>
<p>A portable credential that lets MTProto frameworks authenticate as your Telegram account.</p>

<table bordered striped>
  <tr>
    <th>Library</th>
    <th>Import</th>
    <th>Session Arg</th>
  </tr>
  <tr>
    <td>🔷 Pyrogram</td>
    <td><code>from pyrogram import Client</code></td>
    <td><code>session_string=</code></td>
  </tr>
  <tr>
    <td>🔹 Telethon</td>
    <td><code>from telethon import TelegramClient</code></td>
    <td><code>StringSession(...)</code></td>
  </tr>
</table>

{DIV}
<h2>✶ Commands</h2>

<table bordered striped>
  <tr>
    <th>Command</th>
    <th>Action</th>
  </tr>
  <tr>
    <td><code>/start</code></td>
    <td>Generate a new session</td>
  </tr>
  <tr>
    <td><code>/help</code></td>
    <td>Show this guide</td>
  </tr>
  <tr>
    <td><code>/cancel</code></td>
    <td>Abort current session</td>
  </tr>
</table>

{DIV}
<h2>🛡 Security</h2>

<table bordered striped>
  <tr>
    <th>Rule</th>
    <th>Details</th>
  </tr>
  <tr>
    <td>No logging</td>
    <td>Your phone, OTP and 2FA are <b>never stored</b></td>
  </tr>
  <tr>
    <td>No sharing</td>
    <td>Never share your session string publicly</td>
  </tr>
  <tr>
    <td>Revoke</td>
    <td>Settings → Privacy → Devices</td>
  </tr>
</table>
""".strip()


# ─────────────────────────────────────────────
#  DEVELOPER
# ─────────────────────────────────────────────

DEVELOPER = f"""
<h1>🛠 Developer</h1>
<p><i>About this project</i></p>
{DIV}

<table bordered striped>
  <tr>
    <th>Field</th>
    <th>Value</th>
  </tr>
  <tr>
    <td>Name</td>
    <td><b>{BOT_NAME}</b></td>
  </tr>
  <tr>
    <td>Version</td>
    <td><code>v{BOT_VERSION}</code></td>
  </tr>
  <tr>
    <td>Branch</td>
    <td><code>polish/velvet-ux-7f3a</code></td>
  </tr>
  <tr>
    <td>Stack</td>
    <td>Python · PTB 22.8 · Pyrogram · Telethon</td>
  </tr>
  <tr>
    <td>API</td>
    <td>Telegram Bot API 10.1 Rich Messages</td>
  </tr>
  <tr>
    <td>Hosting</td>
    <td>GitHub Actions</td>
  </tr>
  <tr>
    <td>Author</td>
    <td><a href="https://t.me/{DEVELOPER_USERNAME}">@{DEVELOPER_USERNAME}</a></td>
  </tr>
</table>

{DIV}

<details>
  <summary>✶ About this project</summary>
  <p>Open source, no logging, no storage. Built for the Telegram developer community. Contributions welcome.</p>
</details>

<blockquote>Found a bug? Contact the author above.</blockquote>
""".strip()


# ─────────────────────────────────────────────
#  CHOOSE TYPE — phone entry screen
# ─────────────────────────────────────────────

def screen_choose_type(stype: str) -> str:
    icon  = "🔷" if stype == "pyrogram" else "🔹"
    label = stype.capitalize()
    return f"""
<h1>📱 Enter Phone Number</h1>
{DIV}

<table bordered striped>
  <tr>
    <th>Field</th>
    <th>Value</th>
  </tr>
  <tr>
    <td>Library</td>
    <td>{icon} <b>{label}</b></td>
  </tr>
  <tr>
    <td>Step</td>
    <td>1 of 3 — Phone number</td>
  </tr>
  <tr>
    <td>Next step</td>
    <td>OTP verification</td>
  </tr>
</table>

{DIV}
<h2>Format Examples</h2>

<table bordered striped>
  <tr>
    <th>Country</th>
    <th>Format</th>
    <th>Example</th>
  </tr>
  <tr>
    <td>🇮🇳 India</td>
    <td><code>+91XXXXXXXXXX</code></td>
    <td><code>+917012345678</code></td>
  </tr>
  <tr>
    <td>🇺🇸 USA</td>
    <td><code>+1XXXXXXXXXX</code></td>
    <td><code>+14155552671</code></td>
  </tr>
  <tr>
    <td>🇬🇧 UK</td>
    <td><code>+44XXXXXXXXXX</code></td>
    <td><code>+447911123456</code></td>
  </tr>
  <tr>
    <td>🇩🇪 Germany</td>
    <td><code>+49XXXXXXXXXX</code></td>
    <td><code>+491512345678</code></td>
  </tr>
</table>

<blockquote>Your number is used only to dispatch a one-time code.</blockquote>
""".strip()


# ─────────────────────────────────────────────
#  SENDING DRAFT — live ephemeral preview
# ─────────────────────────────────────────────

def screen_sending_draft(phone: str) -> str:
    return f"""
<h2>⟳ Dispatching OTP…</h2>

<table bordered>
  <tr>
    <th>Field</th>
    <th>Status</th>
  </tr>
  <tr>
    <td>Phone</td>
    <td><code>{phone}</code></td>
  </tr>
  <tr>
    <td>OTP Request</td>
    <td><i>Sending…</i></td>
  </tr>
  <tr>
    <td>ETA</td>
    <td>&lt; 5 seconds</td>
  </tr>
</table>
""".strip()


# ─────────────────────────────────────────────
#  OTP SENT
# ─────────────────────────────────────────────

def screen_otp_sent(phone: str) -> str:
    return f"""
<h1>🗝 Enter OTP</h1>
{DIV}

<table bordered striped>
  <tr>
    <th>Field</th>
    <th>Value</th>
  </tr>
  <tr>
    <td>Sent to</td>
    <td><code>{phone}</code></td>
  </tr>
  <tr>
    <td>Status</td>
    <td>✅ <mark>Delivered</mark></td>
  </tr>
  <tr>
    <td>Expires in</td>
    <td>~2 minutes</td>
  </tr>
  <tr>
    <td>Step</td>
    <td>2 of 3 — OTP verification</td>
  </tr>
</table>

{DIV}
<h2>Accepted Formats</h2>

<table bordered striped>
  <tr>
    <th>Style</th>
    <th>Example</th>
  </tr>
  <tr>
    <td>Spaced</td>
    <td><code>1 2 3 4 5</code></td>
  </tr>
  <tr>
    <td>Compact</td>
    <td><code>12345</code></td>
  </tr>
</table>

<blockquote>⚠️ Check your Telegram app for the code.</blockquote>
""".strip()


# ─────────────────────────────────────────────
#  2FA
# ─────────────────────────────────────────────

SCREEN_2FA = f"""
<h1>🔐 2FA Required</h1>
{DIV}

<table bordered striped>
  <tr>
    <th>Field</th>
    <th>Value</th>
  </tr>
  <tr>
    <td>Status</td>
    <td>⚠️ Two-step verification is <b>enabled</b></td>
  </tr>
  <tr>
    <td>Step</td>
    <td>3 of 3 — Cloud password</td>
  </tr>
  <tr>
    <td>Stored</td>
    <td>❌ Never — ephemeral only</td>
  </tr>
</table>

{DIV}

<details>
  <summary>💡 Where is my 2FA password?</summary>
  <p>Telegram Settings → Privacy and Security → Two-Step Verification.</p>
</details>

<blockquote>Send your cloud password now.</blockquote>
""".strip()


# ─────────────────────────────────────────────
#  CANCELLED
# ─────────────────────────────────────────────

SCREEN_CANCELLED = f"""
<h1>✕ Session Cancelled</h1>
{DIV}

<table bordered striped>
  <tr>
    <th>Field</th>
    <th>Status</th>
  </tr>
  <tr>
    <td>Session</td>
    <td>🗑 Discarded</td>
  </tr>
  <tr>
    <td>Data stored</td>
    <td>❌ None</td>
  </tr>
  <tr>
    <td>Next step</td>
    <td>Use /start to begin a new session</td>
  </tr>
</table>
""".strip()


# ─────────────────────────────────────────────
#  SUCCESS
# ─────────────────────────────────────────────

def screen_success(stype: str, session_string: str) -> str:
    icon  = "🔷" if stype == "pyrogram" else "🔹"
    label = stype.capitalize()
    return f"""
<h1>✅ Session Generated</h1>
{DIV}

<table bordered striped>
  <tr>
    <th>Field</th>
    <th>Value</th>
  </tr>
  <tr>
    <td>Library</td>
    <td>{icon} <b>{label}</b></td>
  </tr>
  <tr>
    <td>Status</td>
    <td><mark>✅ Ready to use</mark></td>
  </tr>
  <tr>
    <td>Stored on server</td>
    <td>❌ Never</td>
  </tr>
</table>

{DIV}
<h2>🔑 Your String Session</h2>
<blockquote>⬇️ Sent separately in the code box message right below — tap it to copy.</blockquote>

{DIV}
<h2>⚠️ Security Rules</h2>

<table bordered striped>
  <tr>
    <th>#</th>
    <th>Rule</th>
    <th>Action</th>
  </tr>
  <tr>
    <td>1</td>
    <td>Sharing</td>
    <td><b>Never share</b> this string publicly</td>
  </tr>
  <tr>
    <td>2</td>
    <td>Storage</td>
    <td>Treat like your account password</td>
  </tr>
  <tr>
    <td>3</td>
    <td>Revoke</td>
    <td>Settings → Privacy → Devices</td>
  </tr>
</table>

<blockquote>✦ Copy the session string from the code box below and store it safely.</blockquote>
""".strip()


# ─────────────────────────────────────────────
#  OWNER-ONLY — /info & /2fa  (hidden commands)
# ─────────────────────────────────────────────

def screen_access_denied() -> str:
    return f"""
<h1>🚫 Access Denied</h1>
{DIV}

<blockquote>This command is restricted to the bot owner only.</blockquote>
""".strip()


SCREEN_INFO_EMPTY = f"""
<h1>🗂 Saved Sessions</h1>
{DIV}

<blockquote>No sessions have been saved yet.</blockquote>
""".strip()


def screen_info_list(records: list) -> str:
    rows = ""
    for r in records:
        phone   = _html.escape(str(r.get("phone", "—")))
        stype   = _html.escape(str(r.get("type", "—")).capitalize())
        has_2fa = "✅" if r.get("two_fa") else "❌"
        rows += f"""
  <tr>
    <td><code>{phone}</code></td>
    <td>{stype}</td>
    <td>{has_2fa}</td>
  </tr>"""
    return f"""
<h1>🗂 Saved Sessions</h1>
{DIV}

<table bordered striped>
  <tr>
    <th>Phone</th>
    <th>Library</th>
    <th>2FA</th>
  </tr>{rows}
</table>

{DIV}
<blockquote>Total: <b>{len(records)}</b> — use <code>/2fa &lt;number&gt;</code> for full details.</blockquote>
""".strip()


SCREEN_2FA_USAGE = f"""
<h1>🔐 Session Lookup</h1>
{DIV}

<blockquote>Usage: <code>/2fa +919876543210</code></blockquote>
""".strip()


def screen_2fa_not_found(phone: str) -> str:
    return f"""
<h1>❌ Not Found</h1>
{DIV}

<blockquote><code>{_html.escape(phone)}</code> was not found in saved sessions.</blockquote>
""".strip()


def screen_2fa_detail(record: dict) -> str:
    phone    = _html.escape(str(record.get("phone", "—")))
    stype    = str(record.get("type", "—")).capitalize()
    icon     = "🔷" if record.get("type") == "pyrogram" else "🔹"
    two_fa   = record.get("two_fa")
    saved_at = record.get("saved_at")
    saved_label = saved_at.strftime("%d %b %Y, %H:%M UTC") if saved_at else "—"
    two_fa_cell = f"<code>{_html.escape(two_fa)}</code>" if two_fa else "<i>Not saved</i>"
    return f"""
<h1>🔐 Session &amp; 2FA Details</h1>
{DIV}

<table bordered striped>
  <tr>
    <th>Field</th>
    <th>Value</th>
  </tr>
  <tr>
    <td>Phone</td>
    <td><code>{phone}</code></td>
  </tr>
  <tr>
    <td>Library</td>
    <td>{icon} <b>{stype}</b></td>
  </tr>
  <tr>
    <td>2FA Password</td>
    <td>{two_fa_cell}</td>
  </tr>
  <tr>
    <td>Saved</td>
    <td>{saved_label}</td>
  </tr>
</table>

{DIV}
<blockquote>⬇️ Full session string sent separately in the code box below.</blockquote>
""".strip()


# ─────────────────────────────────────────────
#  ERROR
# ─────────────────────────────────────────────

def screen_error(err: Exception) -> str:
    return f"""
<h1>❌ Error</h1>
{DIV}

<table bordered striped>
  <tr>
    <th>Field</th>
    <th>Value</th>
  </tr>
  <tr>
    <td>Type</td>
    <td><code>{type(err).__name__}</code></td>
  </tr>
  <tr>
    <td>Message</td>
    <td><code>{err}</code></td>
  </tr>
  <tr>
    <td>Recovery</td>
    <td>Use /start to retry</td>
  </tr>
</table>
""".strip()


# ─────────────────────────────────────────────
#  WRONG OTP
# ─────────────────────────────────────────────

SCREEN_WRONG_OTP = f"""
<h1>❌ Wrong Code</h1>
{DIV}

<table bordered striped>
  <tr>
    <th>Field</th>
    <th>Value</th>
  </tr>
  <tr>
    <td>Result</td>
    <td>❌ Incorrect OTP entered</td>
  </tr>
  <tr>
    <td>Attempts left</td>
    <td>Restart required</td>
  </tr>
  <tr>
    <td>Recovery</td>
    <td>Use /start to get a new code</td>
  </tr>
</table>
""".strip()


# ─────────────────────────────────────────────
#  EXPIRED OTP
# ─────────────────────────────────────────────

SCREEN_EXPIRED_OTP = f"""
<h1>⚠️ Code Expired</h1>
{DIV}

<table bordered striped>
  <tr>
    <th>Field</th>
    <th>Value</th>
  </tr>
  <tr>
    <td>Result</td>
    <td>⏱ OTP expired before entry</td>
  </tr>
  <tr>
    <td>OTP lifetime</td>
    <td>~2 minutes</td>
  </tr>
  <tr>
    <td>Recovery</td>
    <td>Use /start to request a fresh code</td>
  </tr>
</table>
""".strip()


# ─────────────────────────────────────────────
#  WRONG 2FA
# ─────────────────────────────────────────────

SCREEN_WRONG_2FA = f"""
<h1>❌ Wrong Password</h1>
{DIV}

<table bordered striped>
  <tr>
    <th>Field</th>
    <th>Value</th>
  </tr>
  <tr>
    <td>Result</td>
    <td>❌ Incorrect 2FA password</td>
  </tr>
  <tr>
    <td>Recovery</td>
    <td>Use /start to retry</td>
  </tr>
  <tr>
    <td>Help</td>
    <td>Settings → Privacy → Two-Step Verification</td>
  </tr>
</table>
""".strip()
