from message import Message

class User:
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.messages: list[Message] = []
        self.message_count: int = 0
        self.total_toxicity: float = 0.0

    def __repr__(self) -> str:
        return (f"{self.user_id}: message_count {self.message_count}, total_toxicity {self.total_toxicity}")

    def record(self, message: Message) -> None:
        self.messages.append(message)
        self.total_toxicity += message.score.top_score
        self.message_count += 1
