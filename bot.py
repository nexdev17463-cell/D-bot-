import os
import asyncio
from datetime import datetime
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
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    BotCommand,
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)
from telegram.constants import ParseMode

# ─────────────────────────────────────────────
#  ENV
# ─────────────────────────────────────────────
BOT_TOKEN = os.environ["BOT_TOKEN"]
API_ID    = int(os.environ["API_ID"])
API_HASH  = os.environ["API_HASH"]

DEVELOPER_USERNAME = os.environ.get("DEVELOPER_USERNAME", "nexdev17463")
BOT_VERSION        = "2.0.0"

# ─────────────────────────────────────────────
#  STATES
# ─────────────────────────────────────────────
(CHOOSE_TYPE, ENTER_PHONE, ENTER_OTP, ENTER_2FA) = range(4)

user_data_store: dict = {}

# ─────────────────────────────────────────────
#  DESIGN SYSTEM
# ─────────────────────────────────────────────
BRAND   = "⬡"
SEP     = "━━━━━━━━━━━━━━━━━━━━━━"
SEP_SM  = "┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄"
BULLET  = "▸"
TICK    = "✦"
WARN    = "⚠️"
LOCK    = "🔐"
PHONE   = "📱"
KEY_IC  = "🗝"
BOLT    = "⚡"
STAR    = "✶"
INFO_IC = "💡"
DEV_IC  = "🛠"
HELP_IC = "📖"
HOME_IC = "🏠"
CANCEL_IC = "✕"
PYRO_IC = "🔷"
TELE_IC = "🔹"
SUCCESS = "✅"
FAIL    = "❌"
SPIN    = "⟳"


def _header(title: str, subtitle: str = "") -> str:
    lines = [
        f"<b>{BRAND}  {title}</b>",
        f"<code>{SEP}</code>",
    ]
    if subtitle:
        lines.append(f"<i>  {subtitle}</i>")
        lines.append("")
    return "\n".join(lines)


def _footer(note: str = "") -> str:
    lines = ["", f"<code>{SEP_SM}</code>"]
    if note:
        lines.append(f"<i>{INFO_IC}  {note}</i>")
    return "\n".join(lines)


def _kbd_home_cancel() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton(f"{HOME_IC} Restart", callback_data="home"),
        InlineKeyboardButton(f"{CANCEL_IC} Cancel", callback_data="cancel_btn"),
    ]])


def _kbd_start() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(f"{PYRO_IC}  Pyrogram",  callback_data="pyrogram"),
            InlineKeyboardButton(f"{TELE_IC}  Telethon",  callback_data="telethon"),
        ],
        [
            InlineKeyboardButton(f"{HELP_IC}  Help",       callback_data="help"),
            InlineKeyboardButton(f"{DEV_IC}  Developer",  callback_data="developer"),
        ],
    ])


def _kbd_back_home() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton(f"{HOME_IC} Home", callback_data="home"),
    ]])


# ─────────────────────────────────────────────
#  MESSAGES
# ─────────────────────────────────────────────
WELCOME_MSG = (
    f"{_header('String Session Generator', 'Secure • Fast • Open Source')}"
    f"\n"
    f"\n{BULLET} Generate <b>Pyrogram</b> or <b>Telethon</b> string sessions"
    f"\n{BULLET} Your credentials are <b>never stored</b>"
    f"\n{BULLET} Fully ephemeral — session ends after generation"
    f"\n"
    f"\n{TICK}  <b>Select a session library to begin:</b>"
    f"{_footer('Use /cancel at any time to abort')}"
)

HELP_MSG = (
    f"{_header('Help & Usage', 'Everything you need to know')}"
    f"\n"
    f"\n<b>{BOLT} What is a String Session?</b>"
    f"\nA compact credential string that lets userbot"
    f"\nframeworks authenticate as your Telegram account."
    f"\n"
    f"\n<b>{PYRO_IC} Pyrogram</b>"
    f"\nUse with <code>pyrogram</code> based userbots."
    f"\nImport: <code>from pyrogram import Client</code>"
    f"\n"
    f"\n<b>{TELE_IC} Telethon</b>"
    f"\nUse with <code>telethon</code> based userbots."
    f"\nImport: <code>from telethon import TelegramClient</code>"
    f"\n"
    f"\n<b>{LOCK} Security Notice</b>"
    f"\n{BULLET} This bot does <b>not</b> log or store your data"
    f"\n{BULLET} Never share your session string publicly"
    f"\n{BULLET} Revoke at: Settings → Devices"
    f"\n"
    f"\n<b>{STAR} Commands</b>"
    f"\n<code>/start</code>  — Generate a new session"
    f"\n<code>/help</code>   — Show this menu"
    f"\n<code>/cancel</code> — Abort current session"
    f"{_footer()}"
)

DEVELOPER_MSG = (
    f"{_header('Developer', 'About this project')}"
    f"\n"
    f"\n{BULLET} <b>Bot Name</b>  — String Session Generator"
    f"\n{BULLET} <b>Version</b>   — <code>v{BOT_VERSION}</code>"
    f"\n{BULLET} <b>Stack</b>     — Python · PTB 20 · Pyrogram · Telethon"
    f"\n{BULLET} <b>Hosted</b>    — GitHub Actions"
    f"\n"
    f"\n{DEV_IC}  <b>Author</b>"
    f"\n@{DEVELOPER_USERNAME}"
    f"\n"
    f"\n{TICK}  Open source & community driven."
    f"{_footer('Found a bug? Contact the developer')}"
)


# ─────────────────────────────────────────────
#  HANDLERS — NAVIGATION
# ─────────────────────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message:
        await update.message.reply_text(
            WELCOME_MSG,
            reply_markup=_kbd_start(),
            parse_mode=ParseMode.HTML,
        )
    elif update.callback_query:
        await update.callback_query.edit_message_text(
            WELCOME_MSG,
            reply_markup=_kbd_start(),
            parse_mode=ParseMode.HTML,
        )
    return CHOOSE_TYPE


async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        HELP_MSG,
        reply_markup=_kbd_back_home(),
        parse_mode=ParseMode.HTML,
    )


async def cmd_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    data = user_data_store.pop(uid, {})
    client = data.get("client")
    if client:
        try:
            await client.disconnect()
        except Exception:
            pass
    msg = (
        f"{_header('Session Cancelled')}"
        f"\n{CANCEL_IC}  Your session has been discarded."
        f"\n\nUse /start to begin again."
        f"{_footer()}"
    )
    await update.message.reply_text(msg, parse_mode=ParseMode.HTML)
    return ConversationHandler.END


# ─────────────────────────────────────────────
#  HANDLERS — CALLBACKS
# ─────────────────────────────────────────────
async def callback_router(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "home":
        return await start(update, context)

    if data == "help":
        await query.edit_message_text(
            HELP_MSG,
            reply_markup=_kbd_back_home(),
            parse_mode=ParseMode.HTML,
        )
        return CHOOSE_TYPE

    if data == "developer":
        await query.edit_message_text(
            DEVELOPER_MSG,
            reply_markup=_kbd_back_home(),
            parse_mode=ParseMode.HTML,
        )
        return CHOOSE_TYPE

    if data == "cancel_btn":
        uid = query.from_user.id
        d = user_data_store.pop(uid, {})
        client = d.get("client")
        if client:
            try:
                await client.disconnect()
            except Exception:
                pass
        msg = (
            f"{_header('Session Cancelled')}"
            f"\n{CANCEL_IC}  Your session has been discarded."
            f"\n\nUse /start to begin again."
            f"{_footer()}"
        )
        await query.edit_message_text(msg, parse_mode=ParseMode.HTML)
        return ConversationHandler.END

    # pyrogram / telethon selection
    if data in ("pyrogram", "telethon"):
        return await choose_type(update, context)

    return CHOOSE_TYPE


# ─────────────────────────────────────────────
#  HANDLERS — SESSION FLOW  (logic unchanged)
# ─────────────────────────────────────────────
async def choose_type(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    uid   = query.from_user.id
    stype = query.data
    user_data_store[uid] = {"type": stype}

    icon = PYRO_IC if stype == "pyrogram" else TELE_IC
    label = stype.capitalize()

    msg = (
        f"{_header('Enter Phone Number')}"
        f"\n{icon}  Library: <b>{label}</b>"
        f"\n"
        f"\n{PHONE}  Send your phone number with country code:"
        f"\n<code>+917xxxxxxxxx</code>"
        f"\n<code>+14155552671</code>"
        f"{_footer('Your number is used only to send an OTP')}"
    )
    await query.edit_message_text(
        msg,
        reply_markup=_kbd_home_cancel(),
        parse_mode=ParseMode.HTML,
    )
    return ENTER_PHONE


async def enter_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid   = update.message.from_user.id
    phone = update.message.text.strip()
    user_data_store[uid]["phone"] = phone
    stype = user_data_store[uid]["type"]

    sending = await update.message.reply_text(
        f"{SPIN}  <i>Sending OTP to <code>{phone}</code>…</i>",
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

        await sending.delete()

        msg = (
            f"{_header('Enter OTP')}"
            f"\n{SUCCESS}  OTP sent to <code>{phone}</code>"
            f"\n"
            f"\n{KEY_IC}  Enter the code you received:"
            f"\n<code>1 2 3 4 5</code>  or  <code>12345</code>"
            f"{_footer('OTP expires in ~2 minutes')}"
        )
        await update.message.reply_text(
            msg,
            reply_markup=_kbd_home_cancel(),
            parse_mode=ParseMode.HTML,
        )
        return ENTER_OTP

    except Exception as e:
        await sending.delete()
        err_msg = (
            f"{_header('Error', 'Something went wrong')}"
            f"\n{FAIL}  <code>{e}</code>"
            f"\n\nUse /start to try again."
            f"{_footer()}"
        )
        await update.message.reply_text(err_msg, parse_mode=ParseMode.HTML)
        return ConversationHandler.END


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
                msg = (
                    f"{_header('2FA Required')}"
                    f"\n{LOCK}  Two-factor authentication is enabled."
                    f"\n\nSend your <b>2FA password</b>:"
                    f"{_footer('Password is used only for this session')}"
                )
                await update.message.reply_text(
                    msg,
                    reply_markup=_kbd_home_cancel(),
                    parse_mode=ParseMode.HTML,
                )
                return ENTER_2FA
        else:
            try:
                await client.sign_in(phone, pch, otp)
            except SessionPasswordNeeded:
                user_data_store[uid]["needs_2fa"] = True
                msg = (
                    f"{_header('2FA Required')}"
                    f"\n{LOCK}  Two-factor authentication is enabled."
                    f"\n\nSend your <b>2FA password</b>:"
                    f"{_footer('Password is used only for this session')}"
                )
                await update.message.reply_text(
                    msg,
                    reply_markup=_kbd_home_cancel(),
                    parse_mode=ParseMode.HTML,
                )
                return ENTER_2FA

        return await _finish_session(update, uid, client, stype)

    except (PhoneCodeInvalidError, PhoneCodeInvalid):
        await update.message.reply_text(
            f"{_header('Wrong OTP')}\n{FAIL}  Incorrect code. Use /start to retry.{_footer()}",
            parse_mode=ParseMode.HTML,
        )
        return ConversationHandler.END
    except (PhoneCodeExpiredError, PhoneCodeExpired):
        await update.message.reply_text(
            f"{_header('OTP Expired')}\n{WARN}  Code expired. Use /start to retry.{_footer()}",
            parse_mode=ParseMode.HTML,
        )
        return ConversationHandler.END
    except Exception as e:
        await update.message.reply_text(
            f"{_header('Error')}\n{FAIL}  <code>{e}</code>\n\nUse /start to retry.{_footer()}",
            parse_mode=ParseMode.HTML,
        )
        return ConversationHandler.END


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
                    f"{_header('Wrong Password')}\n{FAIL}  Incorrect 2FA. Use /start to retry.{_footer()}",
                    parse_mode=ParseMode.HTML,
                )
                return ConversationHandler.END
        else:
            await client.check_password(password)

        return await _finish_session(update, uid, client, stype)

    except Exception as e:
        await update.message.reply_text(
            f"{_header('Error')}\n{FAIL}  <code>{e}</code>\n\nUse /start to retry.{_footer()}",
            parse_mode=ParseMode.HTML,
        )
        return ConversationHandler.END


async def _finish_session(update, uid, client, session_type):
    try:
        if session_type == "telethon":
            string = client.session.save()
        else:
            string = await client.export_session_string()

        await client.disconnect()
        user_data_store.pop(uid, None)

        label = session_type.capitalize()
        icon  = PYRO_IC if session_type == "pyrogram" else TELE_IC

        msg = (
            f"{_header('Session Generated', 'Copy and store it safely')}"
            f"\n{icon}  <b>{label} String Session</b>"
            f"\n"
            f"\n<code>{string}</code>"
            f"\n"
            f"\n{WARN}  <b>Security Reminders</b>"
            f"\n{BULLET} Never share this string publicly"
            f"\n{BULLET} Treat it like your account password"
            f"\n{BULLET} Revoke at: Settings → Privacy → Devices"
            f"{_footer('Session generation complete')}"
        )
        await update.message.reply_text(
            msg,
            reply_markup=_kbd_back_home(),
            parse_mode=ParseMode.HTML,
        )
    except Exception as e:
        await update.message.reply_text(
            f"{_header('Error')}\n{FAIL}  <code>{e}</code>{_footer()}",
            parse_mode=ParseMode.HTML,
        )

    return ConversationHandler.END


# ─────────────────────────────────────────────
#  BOT COMMANDS (menu bar)
# ─────────────────────────────────────────────
async def post_init(app):
    await app.bot.set_my_commands([
        BotCommand("start",     "⬡  Generate a new session"),
        BotCommand("help",      "📖  Help & usage guide"),
        BotCommand("cancel",    "✕  Cancel current session"),
    ])


# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────
def main():
    app = (
        ApplicationBuilder()
        .token(BOT_TOKEN)
        .post_init(post_init)
        .build()
    )

    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            CHOOSE_TYPE: [CallbackQueryHandler(callback_router)],
            ENTER_PHONE: [
                CallbackQueryHandler(callback_router),
                MessageHandler(filters.TEXT & ~filters.COMMAND, enter_phone),
            ],
            ENTER_OTP: [
                CallbackQueryHandler(callback_router),
                MessageHandler(filters.TEXT & ~filters.COMMAND, enter_otp),
            ],
            ENTER_2FA: [
                CallbackQueryHandler(callback_router),
                MessageHandler(filters.TEXT & ~filters.COMMAND, enter_2fa),
            ],
        },
        fallbacks=[CommandHandler("cancel", cmd_cancel)],
        allow_reentry=True,
    )

    app.add_handler(conv)
    app.add_handler(CommandHandler("help", cmd_help))

    app.run_polling()


if __name__ == "__main__":
    main()
