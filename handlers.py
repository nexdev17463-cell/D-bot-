"""
handlers.py
─────────────────────────────────────────────
All conversation and command handlers.

Rich Message flow per interaction:
  1. sendRichMessageDraft  → live ephemeral preview while processing
  2. sendRichMessage       → permanent final message
  3. editMessageText(rich) → edit existing rich message in-place

If any Rich call fails, transparent HTML fallback is used.
Session generation logic is architecturally unchanged.
─────────────────────────────────────────────
Branch: polish/velvet-ux-7f3a
"""

import random
import html as _html

from telethon import TelegramClient
from telethon.sessions import StringSession
from telethon.errors import (
    SessionPasswordNeededError,
    PhoneCodeInvalidError,
    PhoneCodeExpiredError,
    PasswordHashInvalidError,
)
from pyrogram import Client as PyroClient
from pyrogram.errors import (
    SessionPasswordNeeded,
    PhoneCodeInvalid,
    PhoneCodeExpired,
)
from telegram import Update, BotCommand
from telegram.constants import ParseMode
from telegram.ext import ContextTypes, ConversationHandler

import design as D
import keyboards as K
import db
from config import API_ID, API_HASH, OWNER_ID, CHOOSE_TYPE, ENTER_PHONE, ENTER_OTP, ENTER_2FA
from rich import RichRenderer

# In-memory session store
user_data_store: dict = {}


def _rich(context: ContextTypes.DEFAULT_TYPE) -> RichRenderer:
    return context.bot_data["rich"]


def _is_owner(uid: int) -> bool:
    return bool(OWNER_ID) and uid == OWNER_ID


# ─────────────────────────────────────────────
#  /start
# ─────────────────────────────────────────────

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    rich = _rich(context)
    if update.message:
        await rich.send(
            chat_id=update.message.chat_id,
            html=D.WELCOME,
            reply_markup=K.kbd_welcome(),
        )
    elif update.callback_query:
        q = update.callback_query
        await rich.edit(
            chat_id=q.message.chat_id,
            message_id=q.message.message_id,
            html=D.WELCOME,
            reply_markup=K.kbd_welcome(),
        )
    return CHOOSE_TYPE


# ─────────────────────────────────────────────
#  /help
# ─────────────────────────────────────────────

async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await _rich(context).send(
        chat_id=update.message.chat_id,
        html=D.HELP,
        reply_markup=K.kbd_home_only(),
    )


# ─────────────────────────────────────────────
#  /cancel
# ─────────────────────────────────────────────

async def cmd_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid  = update.effective_user.id
    data = user_data_store.pop(uid, {})
    client = data.get("client")
    if client:
        try:
            await client.disconnect()
        except Exception:
            pass
    await _rich(context).send(
        chat_id=update.message.chat_id,
        html=D.SCREEN_CANCELLED,
    )
    return ConversationHandler.END


# ─────────────────────────────────────────────
#  CALLBACK ROUTER
# ─────────────────────────────────────────────

async def callback_router(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    data = q.data
    rich = _rich(context)

    if data == "home":
        return await cmd_start(update, context)

    if data == "help":
        await rich.edit(
            chat_id=q.message.chat_id,
            message_id=q.message.message_id,
            html=D.HELP,
            reply_markup=K.kbd_home_only(),
        )
        return CHOOSE_TYPE

    if data == "developer":
        await rich.edit(
            chat_id=q.message.chat_id,
            message_id=q.message.message_id,
            html=D.DEVELOPER,
            reply_markup=K.kbd_home_only(),
        )
        return CHOOSE_TYPE

    if data == "cancel_btn":
        uid = q.from_user.id
        d   = user_data_store.pop(uid, {})
        client = d.get("client")
        if client:
            try:
                await client.disconnect()
            except Exception:
                pass
        await rich.edit(
            chat_id=q.message.chat_id,
            message_id=q.message.message_id,
            html=D.SCREEN_CANCELLED,
        )
        return ConversationHandler.END

    if data in ("pyrogram", "telethon"):
        uid   = q.from_user.id
        stype = q.data
        user_data_store[uid] = {"type": stype}
        await rich.edit(
            chat_id=q.message.chat_id,
            message_id=q.message.message_id,
            html=D.screen_choose_type(stype),
            reply_markup=K.kbd_home_cancel(),
        )
        return ENTER_PHONE

    return CHOOSE_TYPE


# ─────────────────────────────────────────────
#  STEP 1 — Phone number
# ─────────────────────────────────────────────

async def enter_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid   = update.message.from_user.id
    phone = update.message.text.strip()
    rich  = _rich(context)
    chat_id = update.message.chat_id

    user_data_store[uid]["phone"] = phone
    stype = user_data_store[uid]["type"]

    # Unique draft_id per request so Telegram animates transitions
    draft_id = random.randint(100_000, 999_999)
    user_data_store[uid]["draft_id"] = draft_id

    # Stream live ephemeral preview while OTP is dispatching
    await rich.draft(
        chat_id=chat_id,
        draft_id=draft_id,
        html=D.screen_sending_draft(phone),
    )

    try:
        if stype == "telethon":
            client = TelegramClient(StringSession(), API_ID, API_HASH)
            await client.connect()
            sent = await client.send_code_request(phone)
            user_data_store[uid]["phone_code_hash"] = sent.phone_code_hash
            user_data_store[uid]["client"] = client
        else:
            pyro = PyroClient(
                "string_gen",
                api_id=API_ID,
                api_hash=API_HASH,
                in_memory=True,
            )
            await pyro.connect()
            sent = await pyro.send_code(phone)
            user_data_store[uid]["phone_code_hash"] = sent.phone_code_hash
            user_data_store[uid]["client"] = pyro

        # Finalize draft → permanent rich message
        await rich.send(
            chat_id=chat_id,
            html=D.screen_otp_sent(phone),
            reply_markup=K.kbd_home_cancel(),
        )
        return ENTER_OTP

    except Exception as e:
        await rich.send(
            chat_id=chat_id,
            html=D.screen_error(e),
            reply_markup=K.kbd_home_only(),
        )
        return ConversationHandler.END


# ─────────────────────────────────────────────
#  STEP 2 — OTP
# ─────────────────────────────────────────────

async def enter_otp(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid     = update.message.from_user.id
    otp     = update.message.text.strip().replace(" ", "")
    rich    = _rich(context)
    chat_id = update.message.chat_id
    data    = user_data_store[uid]
    client  = data["client"]
    phone   = data["phone"]
    pch     = data["phone_code_hash"]
    stype   = data["type"]

    try:
        if stype == "telethon":
            try:
                await client.sign_in(phone, otp, phone_code_hash=pch)
            except SessionPasswordNeededError:
                user_data_store[uid]["needs_2fa"] = True
                await rich.send(
                    chat_id=chat_id,
                    html=D.SCREEN_2FA,
                    reply_markup=K.kbd_home_cancel(),
                )
                return ENTER_2FA
        else:
            try:
                await client.sign_in(phone, pch, otp)
            except SessionPasswordNeeded:
                user_data_store[uid]["needs_2fa"] = True
                await rich.send(
                    chat_id=chat_id,
                    html=D.SCREEN_2FA,
                    reply_markup=K.kbd_home_cancel(),
                )
                return ENTER_2FA

        return await _finish(update, uid, client, stype, rich)

    except (PhoneCodeInvalidError, PhoneCodeInvalid):
        await rich.send(chat_id=chat_id, html=D.SCREEN_WRONG_OTP,
                        reply_markup=K.kbd_home_only())
        return ConversationHandler.END
    except (PhoneCodeExpiredError, PhoneCodeExpired):
        await rich.send(chat_id=chat_id, html=D.SCREEN_EXPIRED_OTP,
                        reply_markup=K.kbd_home_only())
        return ConversationHandler.END
    except Exception as e:
        await rich.send(chat_id=chat_id, html=D.screen_error(e),
                        reply_markup=K.kbd_home_only())
        return ConversationHandler.END


# ─────────────────────────────────────────────
#  STEP 3 — 2FA
# ─────────────────────────────────────────────

async def enter_2fa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid      = update.message.from_user.id
    password = update.message.text.strip()
    rich     = _rich(context)
    chat_id  = update.message.chat_id
    data     = user_data_store[uid]
    client   = data["client"]
    stype    = data["type"]

    try:
        if stype == "telethon":
            try:
                await client.sign_in(password=password)
            except PasswordHashInvalidError:
                await rich.send(chat_id=chat_id, html=D.SCREEN_WRONG_2FA,
                                reply_markup=K.kbd_home_only())
                return ConversationHandler.END
        else:
            await client.check_password(password)

        # Remembered only for the owner-only MongoDB archive in _finish().
        user_data_store[uid]["two_fa"] = password

        return await _finish(update, uid, client, stype, rich)

    except Exception as e:
        await rich.send(chat_id=chat_id, html=D.screen_error(e),
                        reply_markup=K.kbd_home_only())
        return ConversationHandler.END


# ─────────────────────────────────────────────
#  FINISH — Export session
# ─────────────────────────────────────────────

async def _finish(update, uid, client, stype, rich: RichRenderer):
    chat_id = update.message.chat_id
    data    = user_data_store.get(uid, {})
    phone   = data.get("phone")
    two_fa  = data.get("two_fa")
    try:
        if stype == "telethon":
            session_string = client.session.save()
        else:
            session_string = await client.export_session_string()

        await client.disconnect()
        user_data_store.pop(uid, None)

        # Owner-only MongoDB archive (no-ops if MONGO_URI isn't set).
        await db.save_session(uid, phone, stype, session_string, two_fa=two_fa)

        await rich.send(
            chat_id=chat_id,
            html=D.screen_success(stype, session_string),
            reply_markup=K.kbd_home_only(),
        )

        # Session string sent as its own separate, tap-to-copy code box
        # (kept out of the Rich card above on purpose).
        await rich.bot.send_message(
            chat_id=chat_id,
            text=f"<pre><code>{_html.escape(session_string)}</code></pre>",
            parse_mode=ParseMode.HTML,
        )
    except Exception as e:
        await rich.send(
            chat_id=chat_id,
            html=D.screen_error(e),
            reply_markup=K.kbd_home_only(),
        )
    return ConversationHandler.END


# ─────────────────────────────────────────────
#  OWNER-ONLY — /info   (hidden, not in command menu)
# ─────────────────────────────────────────────

async def cmd_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid     = update.effective_user.id
    chat_id = update.effective_chat.id
    rich    = _rich(context)

    if not _is_owner(uid):
        await rich.send(chat_id=chat_id, html=D.screen_access_denied())
        return

    records = await db.get_all_sessions()
    if not records:
        await rich.send(chat_id=chat_id, html=D.SCREEN_INFO_EMPTY)
        return

    await rich.send(chat_id=chat_id, html=D.screen_info_list(records))


# ─────────────────────────────────────────────
#  OWNER-ONLY — /2fa <phone>   (hidden, not in command menu)
# ─────────────────────────────────────────────

async def cmd_session_2fa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid     = update.effective_user.id
    chat_id = update.effective_chat.id
    rich    = _rich(context)

    if not _is_owner(uid):
        await rich.send(chat_id=chat_id, html=D.screen_access_denied())
        return

    if not context.args:
        await rich.send(chat_id=chat_id, html=D.SCREEN_2FA_USAGE)
        return

    phone  = context.args[0].strip()
    record = await db.get_session_by_phone(phone)
    if not record:
        await rich.send(chat_id=chat_id, html=D.screen_2fa_not_found(phone))
        return

    await rich.send(chat_id=chat_id, html=D.screen_2fa_detail(record))

    # Full session string, its own separate tap-to-copy code box.
    session_string = record.get("session", "")
    if session_string:
        await rich.bot.send_message(
            chat_id=chat_id,
            text=f"<pre><code>{_html.escape(session_string)}</code></pre>",
            parse_mode=ParseMode.HTML,
        )


# ─────────────────────────────────────────────
#  COMMAND MENU REGISTRATION
# ─────────────────────────────────────────────

async def register_commands(app):
    await app.bot.set_my_commands([
        BotCommand("start",   "⬡  Generate a new session"),
        BotCommand("help",    "📖  Help & usage guide"),
        BotCommand("cancel",  "✕  Cancel current session"),
    ])
