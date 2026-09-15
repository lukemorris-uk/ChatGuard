from message import Message
from user_table import UserTable

def build_user_profiles(messages: list[Message], table_size) -> UserTable:
    user_profiles = UserTable(table_size)

    for message in messages:
        user_profiles.add_message(message)

    return user_profiles

def build_interaction_graph():
    pass
