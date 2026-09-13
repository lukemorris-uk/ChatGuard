import os
import time
from message import Message
import requests

URL = "https://api.openai.com/v1/moderations"
MODEL = "omni-moderation-latest"
BATCH_SIZE = 64
MAX_RETRIES = 5

def get_key() -> str:
    key = os.environ.get("OPENAI_API_KEY")

    if key is None:
        raise ValueError("Error, api key not set")

    return key

def score_messages(messages: list[Message]) -> list[dict[str, float]]:
    scores: list[dict[str, float]] = []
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
            scores.append(result["category_scores"])
        print(f"{batch} succeeded") #temp for debugging



    if len(scores) != len(messages):
        print(f"Number of messages = {len(messages)}, number of scores = {len(scores)}")
        raise ValueError(f"Error, amount of messages and responses from API does not match")


    return scores

def attach_toxicity(scores, messages: list[Message]) -> list[Message]:
    i: int  = 0
    for m in messages:
        m.toxicity = scores[i]["harassment"]
        i += 1

    return messages

if __name__ == "__main__":
    from chat_parser import parse_file
    messages, errors = parse_file("small.csv")
    scores = score_messages(messages)
    enriched_messages = attach_toxicity(scores, messages)
