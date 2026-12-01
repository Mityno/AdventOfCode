from collections import Counter
from math import dist
import sys


def read_datas():
    numbers = list(map(int, sys.stdin.read().split()))
    return numbers


def main():

    numbers = read_datas()
    numbers_count = list(Counter(numbers).items())
    numbers_count.sort(reverse=True, key=lambda t: t[1])
    top_three = numbers_count[:3]
    acc = 1
    for num, count in top_three:
        acc *= num
    print(acc)

    least_three = numbers_count[-3:]
    acc = 1
    for num, count in least_three:
        acc *= num
    print(acc)


main()
