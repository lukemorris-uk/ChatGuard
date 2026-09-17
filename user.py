from message import Message

class User:
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.messages: list[Message] = []
        self.message_count: int = 0
        self.total_toxicity: float = 0.0

    def record(self, message: Message) -> None:
        self.messages.append(message)
        self.total_toxicity += message.toxicitys[1][1]
        self.message_count += 1
