"""
bot.py
─────────────────────────────────────────────
Entry point. Wires everything together.

Rich Messages:  Bot API 10.1 (June 11, 2026)
Button colors:  Bot API 9.0  (Feb 9, 2026)
Library:        python-telegram-bot 22.8

Required env vars:
    BOT_TOKEN           — from @BotFather
    API_ID              — from my.telegram.org
    API_HASH            — from my.telegram.org
    DEVELOPER_USERNAME  — (optional) your @username
─────────────────────────────────────────────
Branch: polish/velvet-ux-7f3a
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
from rich import RichRenderer
from handlers import (
    cmd_start,
    cmd_help,
    cmd_cancel,
    callback_router,
    enter_phone,
    enter_otp,
    enter_2fa,
    register_commands,
    cmd_info,
    cmd_session_2fa,
)


async def _post_init(app) -> None:
    """Inject RichRenderer into bot_data and register command menu."""
    app.bot_data["rich"] = RichRenderer(app.bot)
    await register_commands(app)


def main() -> None:
    app = (
        ApplicationBuilder()
        .token(BOT_TOKEN)
        .post_init(_post_init)
        .build()
    )

    conv = ConversationHandler(
        entry_points=[CommandHandler("start", cmd_start)],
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

    # Owner-only, hidden commands — intentionally NOT added to
    # register_commands()'s menu, so they never show up as a
    # suggestion in Telegram's command list for anyone.
    app.add_handler(CommandHandler("info", cmd_info))
    app.add_handler(CommandHandler("2fa", cmd_session_2fa))

    app.run_polling()


if __name__ == "__main__":
    main()
