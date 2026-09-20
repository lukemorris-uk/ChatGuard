import os
import time
import requests
from message import Message
from score import Score

URL = "https://api.openai.com/v1/moderations"
MODEL = "omni-moderation-latest"
BATCH_SIZE = 32
MAX_RETRIES = 5
RETRY_STATUS = {429, 500, 502, 503, 504}

def get_key() -> str:
    key = os.environ.get("OPENAI_API_KEY")

    if key is None:
        raise ValueError("Error, api key not set")

    return key

def get_top_score(scores: dict[str, float]) -> tuple[str, float]:
    sorted_scores = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    top_score = sorted_scores[0]
    return top_score

def get_scores_from_api(texts: list[str]) -> list[Score]:
    api_key: str = get_key()
    results = []
    scores: list[Score] = []

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    for batch in range(0, len(texts), BATCH_SIZE):
        body = {
            "model": MODEL,
            "input": texts[batch:batch + BATCH_SIZE],
        }

        for attempt in range(MAX_RETRIES):
            print(f"trying {batch}, attempt {attempt + 1}...")
            try:
                response = requests.post(URL, headers=headers, json=body)
            except(requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
                print(f"network error: {e}")
            else:
                if response.status_code == 200:
                    results.extend(response.json()["results"])
                    break
                if response.status_code not in RETRY_STATUS:
                    buff = response.text[:500]
                    try:
                        details = response.json()["error"]["message"]
                    except(ValueError, KeyError, TypeError):
                        details = f"non json response: {buff}"
                    raise RuntimeError(f"API error {response.status_code}: {details}")
                wait: float = float(response.headers.get("Retry-After", 2 ** attempt))
                print(f"{response.status_code}, retrying in {wait} seconds")
                time.sleep(wait)
                continue
            time.sleep(2**attempt)
        else:
            raise RuntimeError(f"Batch at {batch} failed after {MAX_RETRIES} retries")

        #     if response.status_code == 429:
        #         time.sleep(2**(attempt + 1))
        #         continue
        #     if response.status_code != 200:
        #         body = response.text[:500]
        #         try:
        #             details = response.json()["error"]["message"]
        #         except (ValueError, KeyError, TypeError):
        #             details = f"non-JSON response: {body!r}"
        #         raise RuntimeError(f"API error {response.status_code}: {details}")
        #     else:
        #         result_buff = response.json()["results"]
        #         results.extend(result_buff)
        #         break
        # else:
        #     raise RuntimeError(f"Batch at {batch} failed after {MAX_RETRIES} retries")
        #
        # print(f"{batch} succeeded")

    for result in results:
        top_score = get_top_score(result["category_scores"])
        scores.append(Score(top_score[1], top_score[0], result["flagged"], result["category_scores"]))

    return scores

def score_messages(messages: list[Message]) -> list[Score]:
    texts: list[str] = []

    for m in messages:
        texts.append(m.raw_text)

    results = get_scores_from_api(texts)

    if len(results) != len(messages):
        print(f"Number of messages = {len(messages)}, number of scores = {len(results)}")
        raise ValueError(f"Error, amount of messages and responses from API does not match")

    return results

def enrich_messages(scores: list[Score], messages: list[Message]) -> list[Message]:
    i: int  = 0
    for m in messages:
        m.score = scores[i]
        i += 1

    return messages

if __name__ == "__main__":
    from chat_parser import parse_file
    messages, errors = parse_file("small.csv")
    scores = score_messages(messages)
    enriched_messages = enrich_messages(scores, messages)
