import logging
import asyncio
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

logger = logging.getLogger("NIGHT_SHIFT_SECURITY")

class SecurityManager:
    def __init__(self, bot_app, allowed_chat_id):
        self.bot_app = bot_app
        self.allowed_chat_id = int(allowed_chat_id)
        self.pending_requests = {}

    async def request_permission(self, command_str: str) -> bool:
        """
        Sends a permission request to the user via Telegram and waits for approval.
        This is a blocking call (async) until the user responds.
        """
        logger.info(f"Requesting permission for: {command_str}")
        
        keyboard = [
            [
                InlineKeyboardButton("✅ YES", callback_data=f"PERM_YES"),
                InlineKeyboardButton("❌ NO", callback_data=f"PERM_NO"),
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        message = await self.bot_app.bot.send_message(
            chat_id=self.allowed_chat_id,
            text=f"⚠️ **SECURITY ALERT** ⚠️\n\nSystem requested execution of:\n`{command_str}`\n\nDo you authorize this?",
            parse_mode="Markdown",
            reply_markup=reply_markup
        )
        
        # Create a future to wait for the response
        loop = asyncio.get_running_loop()
        future = loop.create_future()
        
        # Store the future with the message ID so the callback handler can find it
        self.pending_requests[message.message_id] = future
        
        try:
            # Wait for the user to click a button
            result = await future
            return result
        except Exception as e:
            logger.error(f"Error waiting for permission: {e}")
            return False
        finally:
            # Cleanup
            if message.message_id in self.pending_requests:
                del self.pending_requests[message.message_id]

    async def handle_permission_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Callback handler for permission buttons.
        """
        query = update.callback_query
        await query.answer()
        
        message_id = query.message.message_id
        data = query.data
        
        if message_id in self.pending_requests:
            future = self.pending_requests[message_id]
            
            if data == "PERM_YES":
                await query.edit_message_text(text=f"✅ Permission GRANTED for request.")
                if not future.done():
                    future.set_result(True)
            else:
                await query.edit_message_text(text=f"❌ Permission DENIED for request.")
                if not future.done():
                    future.set_result(False)
        else:
            await query.edit_message_text(text="⚠️ Request expired or unknown.")
