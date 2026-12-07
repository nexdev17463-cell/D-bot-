"""
bot.py
─────────────────────────────────────────────
Entry point. Wires handlers into the application.
Branch: polish/velvet-ux-7f3a

Run:
    python bot.py

Required env vars:
    BOT_TOKEN           — your bot token from @BotFather
    API_ID              — from my.telegram.org
    API_HASH            — from my.telegram.org
    DEVELOPER_USERNAME  — (optional) your Telegram @username
─────────────────────────────────────────────
"""

from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ConversationHandler,
    filters,
)

from config import BOT_TOKEN, CHOOSE_TYPE, ENTER_PHONE, ENTER_OTP, ENTER_2FA
from handlers import (
    cmd_start,
    cmd_help,
    cmd_cancel,
    callback_router,
    enter_phone,
    enter_otp,
    enter_2fa,
    register_commands,
)


def main() -> None:
    app = (
        ApplicationBuilder()
        .token(BOT_TOKEN)
        .post_init(register_commands)
        .build()
    )

    # ── Conversation flow ──────────────────────
    conv = ConversationHandler(
        entry_points=[CommandHandler("start", cmd_start)],
        states={
            CHOOSE_TYPE: [
                CallbackQueryHandler(callback_router),
            ],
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
