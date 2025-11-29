import time
import os
import logging
import json
import google.generativeai as genai
from modules.night_shift.config_loader import load_config

# Configure Logging
logging.basicConfig(
    format='%(asctime)s - AUTO_CODER - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger("AUTO_CODER")

class AutonomousCoder:
    def __init__(self, task_file="remote_tasks.md"):
        self.task_file = task_file
        self.config = load_config()
        genai.configure(api_key=self.config["GEMINI_API_KEY"])
        self.model = genai.GenerativeModel("gemini-2.0-flash") # Use stable model

    def read_pending_tasks(self):
        if not os.path.exists(self.task_file):
            return []
        
        with open(self.task_file, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        pending = []
        for i, line in enumerate(lines):
            if "- [ ]" in line:
                # Extract task text: "- [ ] **Date** (Source): Task text"
                parts = line.split("): ", 1)
                if len(parts) > 1:
                    task_text = parts[1].strip()
                    pending.append((i, task_text))
        return pending

    def mark_task_done(self, line_index):
        with open(self.task_file, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        if 0 <= line_index < len(lines):
            lines[line_index] = lines[line_index].replace("- [ ]", "- [x]")
            
        with open(self.task_file, "w", encoding="utf-8") as f:
            f.writelines(lines)

    def execute_task(self, task_text):
        logger.info(f"🤖 AI Working on: {task_text}")
        
        # Context: List files to give AI an idea of structure
        files = [f for f in os.listdir(".") if os.path.isfile(f) or f.endswith(".py")]
        context = f"Project Files: {', '.join(files)}"

        prompt = f"""
        ACT AS: An expert Python developer.
        TASK: {task_text}
        CONTEXT: {context}
        
        INSTRUCTIONS:
        1. Determine which file needs to be created or modified.
        2. Return ONLY a JSON object with the following structure:
        {{
            "filename": "path/to/file.py",
            "content": "full code content here",
            "action": "create_or_overwrite"
        }}
        3. Do not use markdown formatting (```json). Just the raw JSON string.
        4. If the task is just a question or cannot be coded, return {{ "action": "skip", "reason": "..." }}
        """
        
        try:
            response = self.model.generate_content(prompt)
            text_resp = response.text.strip()
            # Clean markdown if present
            if text_resp.startswith("```json"): text_resp = text_resp[7:]
            if text_resp.endswith("```"): text_resp = text_resp[:-3]
            
            plan = json.loads(text_resp)
            
            if plan.get("action") == "create_or_overwrite":
                filename = plan["filename"]
                content = plan["content"]
                
                # Ensure dir exists
                os.makedirs(os.path.dirname(filename) if os.path.dirname(filename) else ".", exist_ok=True)
                
                with open(filename, "w", encoding="utf-8") as f:
                    f.write(content)
                logger.info(f"✅ Created/Updated file: {filename}")
                return True
            else:
                logger.warning(f"⚠️ Skipped: {plan.get('reason')}")
                return True # Mark as done anyway to avoid infinite loop
                
        except Exception as e:
            logger.error(f"❌ Failed to execute task: {e}")
            return False

    def run_loop(self):
        logger.info("🚀 Autonomous Coder started. Watching for tasks...")
        while True:
            tasks = self.read_pending_tasks()
            if tasks:
                logger.info(f"Found {len(tasks)} pending tasks.")
                for index, task_text in tasks:
                    success = self.execute_task(task_text)
                    if success:
                        self.mark_task_done(index)
            
            time.sleep(10) # Check every 10 seconds

if __name__ == "__main__":
    coder = AutonomousCoder()
    coder.run_loop()
