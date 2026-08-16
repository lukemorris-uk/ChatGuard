import csv
from message import Message
from datetime import datetime

DATE_FORMAT = "%Y-%m-%d,%H:%M:%S"

with open("small.csv", newline="", encoding="utf-8") as f:
    table = csv.DictReader(f)
    message_id = 0
    Messages = []
    for row in table:
        timestamp : datetime = datetime.strptime(row["Date"], DATE_FORMAT)
        user_id = row["Username"] + row["User tag"]
        if len(row["Mentions"]) == 0:
            mentions = None
        else:
            mentions = row["Mentions"].split("、")
        m = Message(message_id=message_id, timestamp=timestamp, user_id=user_id, raw_text=row["Content"], mentions=mentions)
        Messages.append(m)
        message_id += 1

print(len(Messages))
print(Messages[16])
