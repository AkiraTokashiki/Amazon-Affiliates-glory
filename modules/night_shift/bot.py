import logging
import os
import asyncio
import random
from datetime import datetime
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters, CallbackQueryHandler
from modules.night_shift.config_loader import load_config
from modules.night_shift.security import SecurityManager
from modules.night_shift.audio_processor import AudioProcessor

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
# Silence httpx logger
logging.getLogger("httpx").setLevel(logging.WARNING)

logger = logging.getLogger("NIGHT_SHIFT_BOT")

# Load Config
try:
    CONFIG = load_config()
except Exception as e:
    logger.critical(str(e))
    exit(1)

# Initialize Modules
from modules.night_shift.remote_dev import RemoteDev
from modules.night_shift.prompt_gen import PromptGenerator

# ... (imports)

# Initialize Modules
audio_processor = AudioProcessor()
prompt_generator = PromptGenerator()
remote_dev = RemoteDev()
security_manager = None # Will be initialized with app

# ... (Emotions/Prompts)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if str(user_id) != CONFIG["ALLOWED_CHAT_ID"]:
        await update.message.reply_text("⛔ Unauthorized access.")
        return

    await update.message.reply_text(
        "🌙 **Night Shift Agent Online**\n\n"
        "I am ready to guard the system and farm voice data.\n"
        "I will challenge you periodically to record voice samples.",
        parse_mode="Markdown"
    )
    
    # Schedule the first challenge
    if context.job_queue:
        context.job_queue.run_once(send_challenge, 10, chat_id=user_id)
        # Schedule recurring challenges (every 30-60 mins - simplified to 30 mins for now)
        context.job_queue.run_repeating(send_challenge, interval=1800, first=1800, chat_id=user_id)
    else:
        await update.message.reply_text("⚠️ **Warning**: Automatic scheduling is disabled (JobQueue missing). Use /challenge to trigger manually.")

async def force_challenge(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Manual trigger for testing"""
    user_id = update.effective_user.id
    if str(user_id) != CONFIG["ALLOWED_CHAT_ID"]:
        return
    
    # Manually trigger the send_challenge function
    # We need to mock a job object or refactor send_challenge to accept chat_id directly
    await send_challenge_direct(context, user_id)

async def send_challenge_direct(context, chat_id):
    """Direct sending logic separated from Job callback"""
    emotion = random.choice(EMOTIONS)
    
    # Generate dynamic prompt
    await context.bot.send_message(chat_id=chat_id, text="🧠 _Thinking of a new scenario..._", parse_mode="Markdown")
    prompt = prompt_generator.generate_prompt(emotion)
    
    await context.bot.send_message(
        chat_id=chat_id,
        text=f"🎙️ **VOICE CHALLENGE**\n\nEmotion: *{emotion.upper()}*\nPrompt: \"{prompt}\"\n\nReply with a Voice Note! 🎤",
        parse_mode="Markdown"
    )
    context.bot_data["last_challenge_emotion"] = emotion

async def send_challenge(context: ContextTypes.DEFAULT_TYPE):
    """JobQueue callback wrapper"""
    job = context.job
    await send_challenge_direct(context, job.chat_id)

async def toggle_dev_mode(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if str(user_id) != CONFIG["ALLOWED_CHAT_ID"]:
        return

    current_mode = context.bot_data.get("mode", "training")
    
    if current_mode == "training":
        context.bot_data["mode"] = "dev"
        await update.message.reply_text("👨‍💻 **Developer Mode ACTIVATED**\n\nSend me voice notes or text. I will log them as tasks for the project.", parse_mode="Markdown")
    else:
        context.bot_data["mode"] = "training"
        await update.message.reply_text("🌙 **Night Shift (Training) Mode ACTIVATED**\n\nI will challenge you for voice samples.", parse_mode="Markdown")

async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if str(user_id) != CONFIG["ALLOWED_CHAT_ID"]:
        return
        
    mode = context.bot_data.get("mode", "training")
    
    if mode == "dev":
        text = update.message.text
        if remote_dev.add_task(text, source="Telegram Text"):
            await update.message.reply_text(f"📝 **Task Saved:**\n_{text}_", parse_mode="Markdown")
        else:
            await update.message.reply_text("❌ Error saving task.")

async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if str(user_id) != CONFIG["ALLOWED_CHAT_ID"]:
        return

    voice = update.message.voice
    file_id = voice.file_id
    
    # Check Mode
    mode = context.bot_data.get("mode", "training")
    
    await update.message.reply_text("📥 Processing...")
    
    new_file = await context.bot.get_file(file_id)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    ogg_path = f"output/temp/voice_{timestamp}.ogg"
    os.makedirs("output/temp", exist_ok=True)
    await new_file.download_to_drive(ogg_path)
    
    if mode == "dev":
        # Dev Mode: Transcribe and Log
        wav_path = f"output/temp/dev_{timestamp}.wav"
        if audio_processor.convert_ogg_to_wav(ogg_path, wav_path):
            text = audio_processor.validate_transcription(wav_path) # Uses Gemini to transcribe
            
            if remote_dev.add_task(text, source="Telegram Voice"):
                await update.message.reply_text(f"👨‍💻 **Dev Task Logged:**\n\n_{text}_", parse_mode="Markdown")
            else:
                await update.message.reply_text("❌ Error logging task.")
            
            # Cleanup
            try: os.remove(ogg_path); os.remove(wav_path)
            except: pass
        else:
            await update.message.reply_text("❌ Audio conversion failed.")
            
    else:
        # Training Mode: Save to Dataset
        emotion = context.bot_data.get("last_challenge_emotion", "neutral")
        wav_filename = f"sample_{timestamp}.wav"
        wav_path = f"dataset/{emotion}/{wav_filename}"
        
        success = audio_processor.convert_ogg_to_wav(ogg_path, wav_path)
        
        if success:
            text = audio_processor.validate_transcription(wav_path)
            await update.message.reply_text(
                f"✅ **Saved to {emotion}**\n\nTranscription: _{text}_",
                parse_mode="Markdown"
            )
            try: os.remove(ogg_path)
            except: pass
        else:
            await update.message.reply_text("❌ Error processing audio.")

# ... (mock_sensitive_command)

async def mock_sensitive_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Test function to trigger the security check manually via /test_security
    """
    user_id = update.effective_user.id
    if str(user_id) != CONFIG["ALLOWED_CHAT_ID"]:
        return

    cmd = "rm -rf / (Simulated)"
    
    # Request permission
    approved = await security_manager.request_permission(cmd)
    
    if approved:
        await update.message.reply_text(f"🚀 Executing: {cmd}")
    else:
        await update.message.reply_text(f"🛑 Aborted: {cmd}")

def run_bot():
    application = ApplicationBuilder().token(CONFIG["TELEGRAM_BOT_TOKEN"]).build()
    
    global security_manager
    security_manager = SecurityManager(application, CONFIG["ALLOWED_CHAT_ID"])

    # Handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("dev", toggle_dev_mode)) # NEW
    application.add_handler(CommandHandler("challenge", force_challenge))
    application.add_handler(CommandHandler("test_security", mock_sensitive_command))
    application.add_handler(MessageHandler(filters.VOICE, handle_voice))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message)) # NEW
    application.add_handler(CallbackQueryHandler(security_manager.handle_permission_callback))

    print("Night Shift Agent is running...")
    application.run_polling()

if __name__ == "__main__":
    run_bot()
