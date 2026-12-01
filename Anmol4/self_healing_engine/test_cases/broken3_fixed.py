import math

def calculate_area(radius)
    if radius < 0:
        return "Invalid"

    area = math.pi * radius * radius

    print("Area is: " + area)

    return area


def main():
    r = input("Enter radius: ")
    r = int(r)

    result = calculate_area(r)

    if result > 50
        print("Large circle")
    else:
        print("Small circle")


main()
