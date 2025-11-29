import logging
import os
from datetime import datetime

logger = logging.getLogger("REMOTE_DEV")

class RemoteDev:
    def __init__(self, task_file="remote_tasks.md"):
        self.task_file = task_file
        # Ensure file exists
        if not os.path.exists(self.task_file):
            with open(self.task_file, "w", encoding="utf-8") as f:
                f.write("# Remote Developer Tasks\n\n")

    def add_task(self, text: str, source: str = "Text") -> str:
        """
        Logs a new task to the markdown file.
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = f"- [ ] **{timestamp}** ({source}): {text}\n"
        
        try:
            with open(self.task_file, "a", encoding="utf-8") as f:
                f.write(entry)
            logger.info(f"Logged task: {text}")
            return True
        except Exception as e:
            logger.error(f"Failed to log task: {e}")
            return False
