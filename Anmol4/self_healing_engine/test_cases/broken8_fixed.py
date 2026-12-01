def merge(a, b):
    result = a + b
    return result


def main():
    x = {"a": 1}
    y = [1, 2, 3]

    z = merge(x, y)

    print(z["a"])


main()
