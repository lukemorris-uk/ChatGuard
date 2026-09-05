import csv
from message import Message
from datetime import datetime

DATE_FORMAT = "%Y-%m-%d,%H:%M:%S"
FIELDNAMES = {"Date", "Username", "User tag", "Content", "Mentions"}

def parse_file(filepath: str) -> tuple[list[Message], list[tuple[int, str]]]:
    with open(filepath, newline="", encoding="utf-8-sig") as f:
        table = csv.DictReader(f)

        if table.fieldnames is None:
            raise ValueError("Error, csv file is empty")

        if not FIELDNAMES.issubset(set(table.fieldnames)):
            print(FIELDNAMES)
            print(set(table.fieldnames))
            raise ValueError("Error, csv file invalid due to missing fields")

        message_id = 0
        linenum = 1
        messages = []
        errors : list[tuple[int, str]] = []
        for row in table:
            linenum += 1
            try:
                timestamp : datetime = datetime.strptime(row["Date"], DATE_FORMAT)
                if not row["Username"]:
                    raise ValueError("empty username field")
                if not row["User tag"]:
                    raise ValueError("empty usertag field")
                user_id = row["Username"] + row["User tag"]
                if len(row["Mentions"]) == 0:
                    mentions = None
                else:
                    mentions = row["Mentions"].split("、")
            except (ValueError, TypeError) as error:
                errors.append(( table.line_num, str(error) ))
                continue
            m = Message(message_id=message_id, timestamp=timestamp, user_id=user_id, raw_text=row["Content"], mentions=mentions)
            messages.append(m)
            message_id += 1

    return messages, errors

if __name__ == "__main__":
    messages, errors = parse_file("example.csv")

    print(len(messages))

    for line, reason in errors:
        print(f"Line {line}: {reason}")
