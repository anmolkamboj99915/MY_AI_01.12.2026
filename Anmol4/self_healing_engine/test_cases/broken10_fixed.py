import json

def load_data(path):
    with open(path) as f:
        data = json.load(f)

    return data


def process(data):
    total = 0

    for item in data:
        total += item["value"]

    avg = total / len(data)

    if avg > 100:
        return HIGH
    return "LOW"


def main():
    data = load_data("data.json")

    result = process(data)

    print("Result:", result.upper())


main()
