from datetime import datetime

class Message:
    def __init__(self, message_id: int, timestamp: datetime, user_id: str, raw_text: str, mentions: list[str] | None = None) -> None:
        self.message_id = message_id
        self.timestamp = timestamp
        self.user_id = user_id
        self.raw_text = raw_text
        self.mentions = mentions
        self.toxicitys: list[tuple[str ,float]]
        self.flagged: bool = False

    def __repr__(self) -> str:
        return f"Message({self.message_id}, {self.timestamp}, {self.user_id!r}, {self.raw_text!r}, {self.mentions})"
