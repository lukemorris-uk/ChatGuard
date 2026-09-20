from message import Message
from user_table import UserTable
from graph import InteractionGraph

def build_user_profiles(messages: list[Message], table_size) -> UserTable:
    user_profiles = UserTable(table_size)

    for message in messages:
        user_profiles.add_message(message)

    return user_profiles

def build_interaction_graph(messages: list[Message]):
    interaction_graph = InteractionGraph()

    for message in messages:
        if message.mentions:
            for mention in message.mentions:
                interaction_graph.add_interaction(message.user_id, mention, message.score.top_score, message.message_id, message.score.flagged)

    return interaction_graph
