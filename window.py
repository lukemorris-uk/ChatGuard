from datetime import datetime, timedelta
from buffer import Buffer
from message import Message

class WindowSnapshot:
    def __init__(self, start_time: datetime, end_time: datetime, message_count: int, flagged_count: int) -> None:
        self.start_time: datetime = start_time
        self.end_time: datetime = end_time
        if message_count < 1:
            raise ValueError("Error: A window must contain at least one message")
        self.message_count: int = message_count
        self.flagged_count: int = flagged_count

    def toxicity_rate(self) -> float:
        return self.flagged_count / self.message_count

class Episode(WindowSnapshot):
    def __init__(self, start_time: datetime, end_time: datetime, message_count: int, flagged_count: int, message_ids: list[int]) -> None:
        super().__init__(start_time, end_time, message_count, flagged_count)
        self.message_ids: list[int] = message_ids

class Window:
    def __init__(self, duration: timedelta) -> None:
        self._messages: Buffer[Message] = Buffer()
        self._flagged_count: int = 0
        self.duration: timedelta = duration

    def add_message(self, message: Message) -> None:
        self._messages.enqueue(message)
        if message.score.flagged:
            self._flagged_count += 1

    def message_count(self) -> int:
        return len(self._messages)

    def flagged_count(self) -> int:
        return self._flagged_count

    def toxicity_rate(self) -> float:
        if len(self._messages) == 0:
            raise ValueError("Divide by 0 error, message number of window is 0")
        return self.flagged_count()/len(self._messages)

    def start_time(self) -> datetime:
        return self._messages.peek_front().timestamp

    def dequeue_expired(self, current: datetime) -> None:
        cutoff = current - self.duration
        while (not self._messages.is_empty()) and self.start_time() < cutoff:
            expired = self._messages.dequeue()
            if expired.score.flagged:
                self._flagged_count -= 1

    def save_window(self) -> WindowSnapshot:
        return WindowSnapshot(self.start_time(), self._messages.peek_rear().timestamp, self.message_count(), self.flagged_count())
