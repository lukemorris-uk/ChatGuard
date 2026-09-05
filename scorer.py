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
    results: list[dict[str, float]] = []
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
                time.sleep(2**attempt)
                continue
            if response.status_code != 200:
                raise RuntimeError(f"Error: code {response.status_code}, {response.json()["error"]["message"]}")
            else:
                temp = response.json()["results"]
                break
        else:
            raise RuntimeError(f"Batch at {batch} failed after {MAX_RETRIES} retries")

        results.extend(temp)
        print(f"{batch} succeeded")



    if len(results) != len(messages):
        raise ValueError(f"Error, amount of messages and responses from API does not match")


    return results

def attach_scores(results, messages: list[Message]) -> None:
    i: int  = 0
    for m in messages:
        m.scores = results[i]["category_scores"]
        i += 1

def get_hate(m: Message) -> float:
    if m.scores is None:
        hate = 0.0
    else:
        hate =  m.scores["hate"]
    return hate

if __name__ == "__main__":
    from parser import parse_file
    messages, errors = parse_file("example.csv")
    results = score_messages(messages)
    attach_scores(results, messages)

    for m in sorted(messages, key=get_hate, reverse=True)[0:5]:
        if m.scores is not None:
            print(f"{m.user_id}: {m.raw_text}, hate = {m.scores["hate"]}")
