"""
rich.py
─────────────────────────────────────────────
Native Telegram Rich Message renderer.

Uses Bot API 10.1 sendRichMessage (June 11, 2026) via PTB's
raw do_api_request layer, since python-telegram-bot v22.8 does
not yet expose Bot.send_rich_message() as a typed wrapper.

InputRichMessage accepts exactly ONE of:
  • html     — server parses into rich blocks (headings, tables,
               blockquotes, details, lists, etc.)
  • markdown — same, markdown flavour
  • blocks   — explicit InputRichBlock list (Bot API 10.2+)

We use the `html` path — Telegram's server renders:
  <h1>/<h2>/<h3>     → section headings
  <ul>/<ol>/<li>     → bullet / numbered lists
  <table>            → native table block
  <blockquote>       → blockquote block
  <details><summary> → expandable details block
  <b><i><code><pre>  → inline rich text
  <a href="...">     → link

sendRichMessageDraft (Bot API 10.1) streams a live ephemeral
preview — PRIVATE CHATS ONLY. Must be finalized with sendRichMessage.
Works perfectly for this bot (all flows are private DMs).

Safe fallback: if the raw call fails (old bot server, rate-limit),
we silently fall back to sendMessage with HTML parse mode.

Button colors (Bot API 9.0+, PTB 22.7+):
  InlineKeyboardButton(..., style="primary"|"success"|"danger")
─────────────────────────────────────────────
"""

from __future__ import annotations

import logging
import random
from typing import Optional

from telegram import Bot, InlineKeyboardMarkup, Message
from telegram.constants import ParseMode

log = logging.getLogger(__name__)

# ── Button color pool ──────────────────────────
_STYLES = ["primary", "success", "danger"]


def rnd_style() -> str:
    return random.choice(_STYLES)


# ─────────────────────────────────────────────
#  CORE RENDERER
# ─────────────────────────────────────────────

class RichRenderer:
    """
    Reusable, bot-instance-bound Rich Message renderer.
    Inject into handlers via app.bot_data["rich"].
    """

    def __init__(self, bot: Bot) -> None:
        self.bot = bot

    # ── send ──────────────────────────────────
    async def send(
        self,
        chat_id: int,
        html: str,
        reply_markup: Optional[InlineKeyboardMarkup] = None,
        disable_notification: bool = False,
    ) -> Optional[Message]:
        """
        Send a native Rich Message via sendRichMessage (Bot API 10.1).
        Falls back to sendMessage with HTML parse mode on any error.
        """
        payload: dict = {
            "chat_id": chat_id,
            "rich_message": {"html": html},
        }
        if disable_notification:
            payload["disable_notification"] = True
        if reply_markup:
            payload["reply_markup"] = reply_markup.to_dict()

        try:
            result = await self.bot.do_api_request(
                "sendRichMessage",
                api_kwargs=payload,
            )
            # do_api_request returns the raw dict; wrap into Message
            return await self._coerce_message(result)
        except Exception as exc:
            log.warning("sendRichMessage failed (%s) — using HTML fallback", exc)
            return await self.bot.send_message(
                chat_id=chat_id,
                text=html,
                parse_mode=ParseMode.HTML,
                reply_markup=reply_markup,
            )

    # ── draft (private chats only) ─────────────
    async def draft(
        self,
        chat_id: int,
        draft_id: int,
        html: str,
    ) -> bool:
        """
        Stream a live ephemeral preview via sendRichMessageDraft.
        Re-sending with the same draft_id animates the transition.
        Only works in private chats — silently ignored in groups.
        Returns True on success, False on failure (non-fatal).
        """
        payload: dict = {
            "chat_id": chat_id,
            "draft_id": draft_id,
            "rich_message": {"html": html},
        }
        try:
            await self.bot.do_api_request(
                "sendRichMessageDraft",
                api_kwargs=payload,
            )
            return True
        except Exception as exc:
            log.debug("sendRichMessageDraft failed (%s) — draft skipped", exc)
            return False

    # ── edit ──────────────────────────────────
    async def edit(
        self,
        chat_id: int,
        message_id: int,
        html: str,
        reply_markup: Optional[InlineKeyboardMarkup] = None,
    ) -> bool:
        """
        Edit a rich message via editMessageText with rich_message param (Bot API 10.1).
        Falls back to edit_message_text with HTML parse_mode.
        """
        payload: dict = {
            "chat_id": chat_id,
            "message_id": message_id,
            "rich_message": {"html": html},
        }
        if reply_markup:
            payload["reply_markup"] = reply_markup.to_dict()

        try:
            await self.bot.do_api_request(
                "editMessageText",
                api_kwargs=payload,
            )
            return True
        except Exception as exc:
            log.debug("editMessageText(rich) failed (%s) — using HTML fallback", exc)
            try:
                await self.bot.edit_message_text(
                    chat_id=chat_id,
                    message_id=message_id,
                    text=html,
                    parse_mode=ParseMode.HTML,
                    reply_markup=reply_markup,
                )
                return True
            except Exception:
                return False

    # ── internal ──────────────────────────────
    async def _coerce_message(self, raw) -> Optional[Message]:
        """
        do_api_request returns a dict or a Message; normalize to Message.
        If it's already a Message object, return as-is.
        """
        if isinstance(raw, Message):
            return raw
        # Raw dict — parse manually if needed; for now just return None
        # (message_id is available in raw["message_id"] if needed)
        return None
