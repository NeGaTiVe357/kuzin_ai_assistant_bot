from datetime import datetime
from config import LOG_FILE


def write_log(event_type: str, user_id: int | None = None, details: str = ""):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    line = f"[{timestamp}] [{event_type}]"

    if user_id is not None:
        line += f" [user_id={user_id}]"

    if details:
        line += f" {details}"

    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write(line + "\n")