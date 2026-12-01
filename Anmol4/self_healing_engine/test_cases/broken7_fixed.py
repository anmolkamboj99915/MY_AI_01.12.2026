def read_file(path):
    f = open(path, "r")
    content = f.read()

    if "error" in content:
        raise Exception("Bad file")

    return content


def main():
    data = read_file("test.txt")
    print(data)


main()
