import threading
import time
from modules.night_shift.bot import run_bot
from modules.night_shift.autonomous_coder import AutonomousCoder

def start_bot():
    # This blocks, so we run it in a thread
    run_bot()

def start_coder():
    coder = AutonomousCoder()
    coder.run_loop()

if __name__ == "__main__":
    print("🌟 STARTING FULL AUTONOMOUS MODE 🌟")
    print("1. Night Shift Agent (Telegram) [ONLINE]")
    print("2. Autonomous Coder (Gemini)    [ONLINE]")
    print("---------------------------------------")
    print("Press Ctrl+C to stop both.")

    # Start Bot in a separate thread
    bot_thread = threading.Thread(target=start_bot, daemon=True)
    bot_thread.start()

    # Run Coder in main thread (or separate, but we need to keep main alive)
    try:
        start_coder()
    except KeyboardInterrupt:
        print("\n🛑 Shutting down systems...")
