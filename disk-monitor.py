import shutil
from datetime import datetime
from pathlib import Path

# Configuration
THRESHOLD_PERCENT = 80.0
LOG_FILE = Path.home() / "automations" / "disk_health.log"

def check_disk():
    total, used, free = shutil.disk_usage("/")
    used_percent = (used / total) * 100
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    status = "WARNING" if used_percent >= THRESHOLD_PERCENT else "OK"
    log_entry = f"[{timestamp}] [{status}] Disk Usage: {used_percent:.2f}% ({used // (2**30)}GB / {total // (2**30)}GB)\n"

    with open(LOG_FILE, "a") as f:
        f.write(log_entry)

if __name__ == "__main__":
    check_disk()

