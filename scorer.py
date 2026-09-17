import os
import time
from message import Message
import requests

URL = "https://api.openai.com/v1/moderations"
MODEL = "omni-moderation-latest"
BATCH_SIZE = 32
MAX_RETRIES = 5

def get_key() -> str:
    key = os.environ.get("OPENAI_API_KEY")

    if key is None:
        raise ValueError("Error, api key not set")

    return key

def score_messages(messages: list[Message]) -> tuple[list[dict[str, float]], list[bool]]:
    scores: tuple[list[dict[str, float]], list[bool]] = [], []
    api_key = get_key()
    texts: list[str] = []

    for m in messages:
        texts.append(m.raw_text)

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    for batch in range(0, len(texts), BATCH_SIZE):
        temp = []
        body = {
            "model": MODEL,
            "input": texts[batch:batch + BATCH_SIZE],
        }

        for attempt in range(MAX_RETRIES):
            print(f"trying {batch}...")
            response = requests.post(URL, headers=headers, json=body)

            if response.status_code == 429:
                time.sleep(2**(attempt + 1))
                continue
            if response.status_code != 200:
                raise RuntimeError(f"Error: code {response.status_code}, {response.json()["error"]["message"]}")
            else:
                temp = response.json()["results"]
                break
        else:
            raise RuntimeError(f"Batch at {batch} failed after {MAX_RETRIES} retries")

        for result in temp:
            scores[0].append(result["category_scores"])
            scores[1].append(result["flagged"])
        print(f"{batch} succeeded") #temp for debugging



    if len(scores) != len(messages):
        print(f"Number of messages = {len(messages)}, number of scores = {len(scores)}")
        raise ValueError(f"Error, amount of messages and responses from API does not match")


    return scores

def get_top_two_scores(scores: dict[str, float]) -> list[tuple[str, float]]:
    top_2_scores = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    return top_2_scores[:2]

def attach_toxicity_and_flags(scores: tuple[list[dict[str, float]], list[bool]], messages: list[Message]) -> list[Message]:
    i: int  = 0
    for m in messages:
        m.toxicitys = get_top_two_scores(scores[0][i])
        m.flagged = scores[1][i]
        i += 1

    return messages

if __name__ == "__main__":
    from chat_parser import parse_file
    messages, errors = parse_file("small.csv")
    scores = score_messages(messages)
    enriched_messages = attach_toxicity_and_flags(scores, messages)
