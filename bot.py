import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters, CallbackQueryHandler
import openai
import asyncio

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Environment variables
TOKEN = os.getenv("BOT_TOKEN")
OPENAI_API_KEY = os.getenv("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")
openai.api_key = OPENAI_API_KEY

# /start command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🤖 Bot is online ✅\nType anything and I will reply!")

# /help command
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("/start - Start bot\n/help - Show this message\n/menu - Show buttons\nType anything to chat with AI")

# AI chat handler
async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    try:
        response = await asyncio.to_thread(
            lambda: openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": user_text}],
                max_tokens=200
            )
        )
        reply = response.choices[0].message.content
        await update.message.reply_text(reply)
    except Exception as e:
        logger.error(e)
        await update.message.reply_text("⚠️ Something went wrong!")

# Menu with inline buttons
async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("Help", callback_data="help")],
        [InlineKeyboardButton("Ping", callback_data="ping")]
    ]
    await update.message.reply_text("Choose an option:", reply_markup=InlineKeyboardMarkup(keyboard))

# Button clicks handler
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "help":
        await query.edit_message_text("Use /help to see all commands!")
    elif query.data == "ping":
        await query.edit_message_text("🏓 Pong!")

# Main function
async def main():
    app = ApplicationBuilder().token(TOKEN).build()

    # Commands
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("menu", menu))

    # Message handler for AI chat
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))

    # Button handler
    app.add_handler(CallbackQueryHandler(button_handler))

    print("Bot is online ✅")
    await app.run_polling()

if __name__ == "__main__":
    asyncio.run(main())
