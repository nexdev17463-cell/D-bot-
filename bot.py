import os
import asyncio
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
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)

BOT_TOKEN = os.environ["BOT_TOKEN"]
API_ID = int(os.environ["API_ID"])
API_HASH = os.environ["API_HASH"]

(CHOOSE_TYPE, ENTER_PHONE, ENTER_OTP, ENTER_2FA) = range(4)

user_data_store: dict = {}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [
            InlineKeyboardButton("Pyrogram", callback_data="pyrogram"),
            InlineKeyboardButton("Telethon", callback_data="telethon"),
        ]
    ]
    await update.message.reply_text(
        "*Telegram String Session Generator*\n\nSelect session type:",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown",
    )
    return CHOOSE_TYPE


async def choose_type(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    uid = query.from_user.id
    session_type = query.data
    user_data_store[uid] = {"type": session_type}
    await query.edit_message_text(
        f"Selected: *{session_type.capitalize()}*\n\nSend phone number with country code.\nExample: `+917xxxxxxxx`",
        parse_mode="Markdown",
    )
    return ENTER_PHONE


async def enter_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.message.from_user.id
    phone = update.message.text.strip()
    user_data_store[uid]["phone"] = phone
    session_type = user_data_store[uid]["type"]

    await update.message.reply_text("Sending OTP... please wait.")

    try:
        if session_type == "telethon":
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

        await update.message.reply_text(
            "OTP sent! Enter the OTP.\nFormat: `1 2 3 4 5` or `12345`",
            parse_mode="Markdown",
        )
        return ENTER_OTP

    except Exception as e:
        await update.message.reply_text(f"Error: `{e}`", parse_mode="Markdown")
        return ConversationHandler.END


async def enter_otp(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.message.from_user.id
    otp = update.message.text.strip().replace(" ", "")
    data = user_data_store[uid]
    client = data["client"]
    phone = data["phone"]
    phone_code_hash = data["phone_code_hash"]
    session_type = data["type"]

    try:
        if session_type == "telethon":
            try:
                await client.sign_in(phone, otp, phone_code_hash=phone_code_hash)
            except SessionPasswordNeededError:
                user_data_store[uid]["needs_2fa"] = True
                await update.message.reply_text("2FA enabled. Send your 2FA password:")
                return ENTER_2FA
        else:
            try:
                await client.sign_in(phone, phone_code_hash, otp)
            except SessionPasswordNeeded:
                user_data_store[uid]["needs_2fa"] = True
                await update.message.reply_text("2FA enabled. Send your 2FA password:")
                return ENTER_2FA

        return await _finish_session(update, uid, client, session_type)

    except (PhoneCodeInvalidError, PhoneCodeInvalid):
        await update.message.reply_text("Wrong OTP. Try /start again.")
        return ConversationHandler.END
    except (PhoneCodeExpiredError, PhoneCodeExpired):
        await update.message.reply_text("OTP expired. Try /start again.")
        return ConversationHandler.END
    except Exception as e:
        await update.message.reply_text(f"Error: `{e}`", parse_mode="Markdown")
        return ConversationHandler.END


async def enter_2fa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.message.from_user.id
    password = update.message.text.strip()
    data = user_data_store[uid]
    client = data["client"]
    session_type = data["type"]

    try:
        if session_type == "telethon":
            try:
                await client.sign_in(password=password)
            except PasswordHashInvalidError:
                await update.message.reply_text("Wrong 2FA password. Try /start again.")
                return ConversationHandler.END
        else:
            await client.check_password(password)

        return await _finish_session(update, uid, client, session_type)

    except Exception as e:
        await update.message.reply_text(f"Error: `{e}`", parse_mode="Markdown")
        return ConversationHandler.END


async def _finish_session(update, uid, client, session_type):
    try:
        if session_type == "telethon":
            string = client.session.save()
        else:
            string = await client.export_session_string()

        await client.disconnect()
        user_data_store.pop(uid, None)

        await update.message.reply_text(
            f"*{session_type.capitalize()} String Session:*\n\n`{string}`\n\n"
            "Keep this safe. Do not share it with anyone.",
            parse_mode="Markdown",
        )
    except Exception as e:
        await update.message.reply_text(f"Error: `{e}`", parse_mode="Markdown")

    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    data = user_data_store.pop(uid, {})
    client = data.get("client")
    if client:
        try:
            await client.disconnect()
        except Exception:
            pass
    await update.message.reply_text("Cancelled.")
    return ConversationHandler.END


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            CHOOSE_TYPE: [CallbackQueryHandler(choose_type)],
            ENTER_PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, enter_phone)],
            ENTER_OTP: [MessageHandler(filters.TEXT & ~filters.COMMAND, enter_otp)],
            ENTER_2FA: [MessageHandler(filters.TEXT & ~filters.COMMAND, enter_2fa)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    app.add_handler(conv)
    app.run_polling()


if __name__ == "__main__":
    main()
