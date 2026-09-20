import json
import chat_parser
import scorer
import group_and_detect_patterns

def load_config(filepath: str) -> dict:
    with open(filepath, "r") as file:
        return json.load(file)

def main(csv_file) -> None:
    config = load_config("config.json")
    messages, errors = chat_parser.parse_file(csv_file)
    scores = scorer.score_messages(messages)
    enriched_messages = scorer.enrich_messages(scores, messages)
    user_table = group_and_detect_patterns.build_user_profiles(enriched_messages, config["table_size"])
    users = user_table.all_users()
    for user in users:
        print(user)

if __name__ == "__main__":
    main("small.csv")
