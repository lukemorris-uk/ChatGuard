# scratch file for testing how an api works and experimentation
import os
import requests

api_key = os.environ.get("OPENAI_API_KEY")

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}
body = {
    "model": "omni-moderation-latest",
    "input": ["i hate you", "i love you"],
}

response = requests.post("https://api.openai.com/v1/moderations", headers=headers, json=body)

print(response.status_code)

data = response.json()

print(data["results"][0]["category_scores"]["harassment"])
print(data["results"][1]["category_scores"]["harassment"])
print(data["results"][0]["categories"]["harassment"])

with open("test_response.json", "w") as f:
    f.write(response.text)
