import os
import logging
import subprocess
import google.generativeai as genai
from modules.night_shift.config_loader import load_config

logger = logging.getLogger("NIGHT_SHIFT_AUDIO")

class AudioProcessor:
    def __init__(self, dataset_path="dataset"):
        self.dataset_path = dataset_path
        
        # Load Config to get API Key
        try:
            config = load_config()
            api_key = config["GEMINI_API_KEY"]
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel("gemini-2.0-flash")
            logger.info("Gemini 2.0 Flash loaded for audio transcription.")
        except Exception as e:
            logger.error(f"Failed to configure Gemini: {e}")
            self.model = None

    def convert_ogg_to_wav(self, input_path: str, output_path: str):
        """
        Converts OGG (Telegram voice) to WAV (22050Hz Mono) using FFmpeg.
        """
        ffmpeg_cmd = os.getenv("FFMPEG_PATH", "ffmpeg")
        
        try:
            # ffmpeg -i input.ogg -af "afftdn=nf=-25" -ac 1 -ar 22050 output.wav
            # afftdn: FFT-based noise reduction. nf=-25dB noise floor.
            command = [
                ffmpeg_cmd, "-y",
                "-i", input_path,
                "-af", "afftdn=nf=-25", 
                "-ac", "1",
                "-ar", "22050",
                output_path
            ]
            subprocess.run(command, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            logger.info(f"Converted {input_path} to {output_path}")
            return True
        except subprocess.CalledProcessError as e:
            logger.error(f"FFmpeg conversion failed: {e}")
            return False
        except FileNotFoundError:
            logger.error(f"FFmpeg not found at '{ffmpeg_cmd}'. Please install FFmpeg and add it to PATH or set FFMPEG_PATH in .env.")
            return False

    def validate_transcription(self, audio_path: str, expected_text: str = None) -> str:
        """
        Transcribes the audio using Gemini 2.0 Flash.
        """
        if not self.model:
            logger.warning("Gemini model not loaded. Skipping transcription.")
            return ""

        try:
            logger.info(f"Uploading {audio_path} to Gemini...")
            audio_file = genai.upload_file(audio_path)
            
            prompt = "Transcribe this audio exactly as spoken. Output ONLY the transcription."
            
            response = self.model.generate_content([prompt, audio_file])
            text = response.text.strip()
            
            logger.info(f"Transcribed text: {text}")
            return text
        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            return ""
