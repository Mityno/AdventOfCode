import re
from statistics import multimode
import time
from typing import Callable

RE_NUMBER = re.compile(r"\[(\d)\]")
RE_MULT = re.compile(r"\[\*(\d)\]")
RE_DIV = re.compile(r"\[/(\d)\]")
RE_REPLACE = re.compile(r"\[(\d)->(\d)\]")
RE_OCTAL = re.compile(r"\[oct\]")
RE_BACKSPACE = re.compile(r"\[bksp\]")


def read_datas():
    operators = input().split()
    return operators


def add_number(num: int):
    def inner(value: int):
        return value * 10 + num

    return inner


def mult_number(num: int):
    def inner(value: int):
        return value * num

    return inner


def div_number(num: int):
    def inner(value: int):
        return value // num

    return inner


def replace_number(a: int, b: int):
    def inner(value: int):
        return int(str(value).replace(str(a), str(b)).lstrip("0") or "0")

    return inner


def octal():
    def inner(value: int):
        return int(oct(value)[2:])

    return inner


def backspace():
    def inner(value: int):
        return value // 10

    return inner


def parse_operators(operators: list[str]):
    operations: list[Callable[[int], int]] = []
    for op in operators:
        if RE_NUMBER.match(op):
            num = int(RE_NUMBER.findall(op)[0])
            operations.append(add_number(num))
        elif RE_MULT.match(op):
            num = int(RE_MULT.findall(op)[0])
            operations.append(mult_number(num))
        elif RE_DIV.match(op):
            num = int(RE_DIV.findall(op)[0])
            operations.append(div_number(num))
        elif RE_REPLACE.match(op):
            a, b = map(int, RE_REPLACE.findall(op)[0])
            operations.append(replace_number(a, b))
        elif RE_OCTAL.match(op):
            operations.append(octal())
        elif RE_BACKSPACE.match(op):
            operations.append(backspace())
        else:
            raise ValueError(f"unexpected operation {op}")

    return operations


def get_reachable_numbers_3_steps(operations: list[Callable[[int], int]]) -> set[int]:

    reachable_numbers: set[int] = set([0])

    base = 0
    for func in operations:
        stage_one = func(base)
        reachable_numbers.add(stage_one)

        for func in operations:
            stage_two = func(stage_one)
            reachable_numbers.add(stage_two)

            for func in operations:
                stage_three = func(stage_two)
                reachable_numbers.add(stage_three)

    return reachable_numbers


def get_reachable_numbers_unbounded(operations: list[Callable[[int], int]]) -> set[int]:

    remaining = set([0])
    seen = remaining.copy()
    done: set[int] = set()

    while remaining:
        base = remaining.pop()
        done.add(base)

        for func in operations:
            new_num = func(base)

            if new_num >= 1e4:
                continue

            if new_num not in seen:
                remaining.add(new_num)
                seen.add(new_num)

    return seen


def main():
    operators = read_datas()
    print(operators)

    operations = parse_operators(operators)

    bef = time.perf_counter()
    numbers = get_reachable_numbers_3_steps(operations)
    result = sum(numbers)
    aft = time.perf_counter()
    print(f"Part one in {aft-bef:.3f}s, result {result}")

    bef = time.perf_counter()
    numbers = get_reachable_numbers_unbounded(operations)
    result = sum(numbers)
    aft = time.perf_counter()
    print(f"Part two in {aft-bef:.3f}s, result {result}")


main()
