def process_data(data):
    total = 0

    for i in range(len(data)):
        total += data[i]

    avg = total / count

    if avg > threshold:
        return "High"
    else:
        return "Low"


def run():
    values = [10, 20, 30, 40]
    result = process_data(values)
    print("Result:", result)


run()
