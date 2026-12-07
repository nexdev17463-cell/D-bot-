"""
handlers.py
─────────────────────────────────────────────
All conversation handlers and command handlers.

Session generation logic is architecturally unchanged
from the original bot. Only the UI layer has been
elevated to the Velvet design system.
─────────────────────────────────────────────
Branch: polish/velvet-ux-7f3a
"""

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
from telegram.ext import (
    ContextTypes,
    ConversationHandler,
)

from config import (
    API_ID,
    API_HASH,
    CHOOSE_TYPE,
    ENTER_PHONE,
    ENTER_OTP,
    ENTER_2FA,
)
import design as D
import keyboards as K

# In-memory session store (uid → session data)
user_data_store: dict = {}


# ─────────────────────────────────────────────
#  ENTRY — /start
# ─────────────────────────────────────────────

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Entry point. Works from both message and callback."""
    if update.message:
        await update.message.reply_text(
            D.WELCOME,
            reply_markup=K.kbd_welcome(),
            parse_mode=ParseMode.HTML,
        )
    elif update.callback_query:
        await update.callback_query.edit_message_text(
            D.WELCOME,
            reply_markup=K.kbd_welcome(),
            parse_mode=ParseMode.HTML,
        )
    return CHOOSE_TYPE


# ─────────────────────────────────────────────
#  COMMAND — /help
# ─────────────────────────────────────────────

async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        D.HELP,
        reply_markup=K.kbd_home_only(),
        parse_mode=ParseMode.HTML,
    )


# ─────────────────────────────────────────────
#  COMMAND — /cancel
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
    await update.message.reply_text(
        D.SCREEN_CANCELLED,
        parse_mode=ParseMode.HTML,
    )
    return ConversationHandler.END


# ─────────────────────────────────────────────
#  CALLBACK ROUTER  (CHOOSE_TYPE state)
# ─────────────────────────────────────────────

async def callback_router(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Routes all inline button callbacks.
    Handles: home, help, developer, cancel_btn, pyrogram, telethon.
    """
    query = update.callback_query
    await query.answer()
    data  = query.data

    # ── Navigation ─────────────────────────────
    if data == "home":
        return await cmd_start(update, context)

    if data == "help":
        await query.edit_message_text(
            D.HELP,
            reply_markup=K.kbd_home_only(),
            parse_mode=ParseMode.HTML,
        )
        return CHOOSE_TYPE

    if data == "developer":
        await query.edit_message_text(
            D.DEVELOPER,
            reply_markup=K.kbd_home_only(),
            parse_mode=ParseMode.HTML,
        )
        return CHOOSE_TYPE

    if data == "cancel_btn":
        uid = query.from_user.id
        d   = user_data_store.pop(uid, {})
        client = d.get("client")
        if client:
            try:
                await client.disconnect()
            except Exception:
                pass
        await query.edit_message_text(
            D.SCREEN_CANCELLED,
            parse_mode=ParseMode.HTML,
        )
        return ConversationHandler.END

    # ── Library selection ───────────────────────
    if data in ("pyrogram", "telethon"):
        return await _handle_choose_type(update, context)

    return CHOOSE_TYPE


async def _handle_choose_type(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Store chosen library and ask for phone number."""
    query = update.callback_query
    uid   = query.from_user.id
    stype = query.data
    user_data_store[uid] = {"type": stype}

    await query.edit_message_text(
        D.screen_choose_type(stype),
        reply_markup=K.kbd_home_cancel(),
        parse_mode=ParseMode.HTML,
    )
    return ENTER_PHONE


# ─────────────────────────────────────────────
#  STEP 1 — Phone number
# ─────────────────────────────────────────────

async def enter_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid   = update.message.from_user.id
    phone = update.message.text.strip()
    user_data_store[uid]["phone"] = phone
    stype = user_data_store[uid]["type"]

    # Live progress message (edited on success/failure)
    progress = await update.message.reply_text(
        D.screen_sending_otp(phone),
        parse_mode=ParseMode.HTML,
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

        await progress.edit_text(
            D.screen_otp_sent(phone),
            reply_markup=K.kbd_home_cancel(),
            parse_mode=ParseMode.HTML,
        )
        return ENTER_OTP

    except Exception as e:
        await progress.edit_text(
            D.screen_error(e),
            reply_markup=K.kbd_home_only(),
            parse_mode=ParseMode.HTML,
        )
        return ConversationHandler.END


# ─────────────────────────────────────────────
#  STEP 2 — OTP
# ─────────────────────────────────────────────

async def enter_otp(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid   = update.message.from_user.id
    otp   = update.message.text.strip().replace(" ", "")
    data  = user_data_store[uid]
    client = data["client"]
    phone  = data["phone"]
    pch    = data["phone_code_hash"]
    stype  = data["type"]

    try:
        if stype == "telethon":
            try:
                await client.sign_in(phone, otp, phone_code_hash=pch)
            except SessionPasswordNeededError:
                user_data_store[uid]["needs_2fa"] = True
                await update.message.reply_text(
                    D.SCREEN_2FA,
                    reply_markup=K.kbd_home_cancel(),
                    parse_mode=ParseMode.HTML,
                )
                return ENTER_2FA
        else:
            try:
                await client.sign_in(phone, pch, otp)
            except SessionPasswordNeeded:
                user_data_store[uid]["needs_2fa"] = True
                await update.message.reply_text(
                    D.SCREEN_2FA,
                    reply_markup=K.kbd_home_cancel(),
                    parse_mode=ParseMode.HTML,
                )
                return ENTER_2FA

        return await _finish_session(update, uid, client, stype)

    except (PhoneCodeInvalidError, PhoneCodeInvalid):
        await update.message.reply_text(
            D.SCREEN_WRONG_OTP,
            reply_markup=K.kbd_home_only(),
            parse_mode=ParseMode.HTML,
        )
        return ConversationHandler.END

    except (PhoneCodeExpiredError, PhoneCodeExpired):
        await update.message.reply_text(
            D.SCREEN_EXPIRED_OTP,
            reply_markup=K.kbd_home_only(),
            parse_mode=ParseMode.HTML,
        )
        return ConversationHandler.END

    except Exception as e:
        await update.message.reply_text(
            D.screen_error(e),
            reply_markup=K.kbd_home_only(),
            parse_mode=ParseMode.HTML,
        )
        return ConversationHandler.END


# ─────────────────────────────────────────────
#  STEP 3 — 2FA (optional)
# ─────────────────────────────────────────────

async def enter_2fa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid      = update.message.from_user.id
    password = update.message.text.strip()
    data     = user_data_store[uid]
    client   = data["client"]
    stype    = data["type"]

    try:
        if stype == "telethon":
            try:
                await client.sign_in(password=password)
            except PasswordHashInvalidError:
                await update.message.reply_text(
                    D.SCREEN_WRONG_2FA,
                    reply_markup=K.kbd_home_only(),
                    parse_mode=ParseMode.HTML,
                )
                return ConversationHandler.END
        else:
            await client.check_password(password)

        return await _finish_session(update, uid, client, stype)

    except Exception as e:
        await update.message.reply_text(
            D.screen_error(e),
            reply_markup=K.kbd_home_only(),
            parse_mode=ParseMode.HTML,
        )
        return ConversationHandler.END


# ─────────────────────────────────────────────
#  FINISH — Export session string
# ─────────────────────────────────────────────

async def _finish_session(update, uid, client, stype):
    """Export session string and display it. Core logic unchanged."""
    try:
        if stype == "telethon":
            session_string = client.session.save()
        else:
            session_string = await client.export_session_string()

        await client.disconnect()
        user_data_store.pop(uid, None)

        await update.message.reply_text(
            D.screen_success(stype, session_string),
            reply_markup=K.kbd_home_only(),
            parse_mode=ParseMode.HTML,
        )

    except Exception as e:
        await update.message.reply_text(
            D.screen_error(e),
            reply_markup=K.kbd_home_only(),
            parse_mode=ParseMode.HTML,
        )

    return ConversationHandler.END


# ─────────────────────────────────────────────
#  BOT COMMAND MENU (menu bar registration)
# ─────────────────────────────────────────────

async def register_commands(app):
    """Register /commands in Telegram's bottom menu bar."""
    await app.bot.set_my_commands([
        BotCommand("start",   "⬡  Generate a new session"),
        BotCommand("help",    "📖  Help & usage guide"),
        BotCommand("cancel",  "✕  Cancel current session"),
    ])
