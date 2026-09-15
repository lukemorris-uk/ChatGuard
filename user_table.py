from message import Message
from user import User

class UserTable:
    def __init__(self, table_size: int) -> None:
        self.table_size = table_size
        self.table: list[list[User]] = [[] for _ in range(table_size)]

    def get_user(self, user_id: str) -> User | None:
        index = self.__hash(user_id)
        for user in self.table[index]:
            if user.user_id == user_id:
                return user

        return None

    def add_message(self, message: Message) -> None:
        if message.mentions is not None:
            mentions = message.mentions
            for user_id in mentions:
                index = self.__hash(user_id)
                for user in self.table[index]:
                    if user.user_id == user_id:
                        break
                else:
                    new_user = User(user_id)
                    self.table[index].append(new_user)

        index = self.__hash(message.user_id)
        for user in self.table[index]:
            if user.user_id == message.user_id:
                user.record(message)
                return
        new_user = User(message.user_id)
        new_user.record(message)
        self.table[index].append(new_user)

    def all_users(self) -> list[User]:
        users: list[User] = []
        for bucket in self.table:
            for user in bucket:
                users.append(user)

        return users


    def __hash(self, user_id: str) -> int:
        h = 0
        for c in user_id:
            h = ((h * 31) + ord(c)) % self.table_size
        return h

