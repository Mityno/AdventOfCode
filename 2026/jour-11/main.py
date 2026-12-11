import sys
from typing import Callable


def read_datas():
    instructions = list(map(str.strip, sys.stdin.readlines()))
    return instructions


def add(val: int):
    def inner(acc: int):
        return acc + val

    return inner


def reverse_add(val: int):
    def inner(acc: int):
        return acc - val

    return inner


def rsub(val: int):
    def inner(acc: int):
        return val - acc

    return inner


def reverse_rsub(val: int):
    # Is it's own opposite
    return rsub(val)


def gt(val: int):
    def inner(acc: int):
        return acc > val

    return inner


def lt(val: int):
    def inner(acc: int):
        return acc < val

    return inner


def comp_true():
    def inner(acc: int):
        return True

    return inner


operation_t = Callable[[int], int]
predicate_t = Callable[[int], bool]
instruction_t = tuple[operation_t, predicate_t]


def parse_instructions(raw_instructions: list[str]):

    instructions: list[instruction_t] = []
    for inst in raw_instructions:
        parts = inst.split()
        if "+" in parts:
            operation = add(int(parts[4]))
        elif "-" in parts:
            operation = rsub(int(parts[2]))
        else:
            raise ValueError(f"cannot understand operation for instruction {inst!r}")

        if "if" in parts:
            if "<" in parts:
                predicate = lt(int(parts[-1]))
            elif ">" in parts:
                predicate = gt(int(parts[-1]))
            else:
                raise ValueError(
                    f"cannot understand predicate for instruction {inst!r}"
                )
        else:
            predicate = comp_true()

        instructions.append((operation, predicate))

    return instructions


def parse_reverse_instructions(raw_instructions: list[str]):

    instructions: list[instruction_t] = []
    for inst in raw_instructions:
        parts = inst.split()
        if "+" in parts:
            operation = reverse_add(int(parts[4]))
        elif "-" in parts:
            operation = reverse_rsub(int(parts[2]))
        else:
            raise ValueError(f"cannot understand operation for instruction {inst!r}")

        if "if" in parts:
            if "<" in parts:
                predicate = lt(int(parts[-1]))
            elif ">" in parts:
                predicate = gt(int(parts[-1]))
            else:
                raise ValueError(
                    f"cannot understand predicate for instruction {inst!r}"
                )
        else:
            predicate = comp_true()

        instructions.append((operation, predicate))

    return instructions


def run_instructions(base: int, instructions: list[instruction_t]):

    acc = base
    for operation, predicate in instructions:
        if predicate(acc):
            acc = operation(acc)

    return acc


def run_reverse_instructions_dfs(goal: int, instructions: list[instruction_t]):

    solutions: set[int] = set()

    def inner(acc: int, index: int):
        if index < 0:
            print(len(solutions))
            solutions.add(acc)
            return

        operation, predicate = instructions[index]
        prev = operation(acc)
        if predicate(prev):
            inner(prev, index - 1)

        if not predicate(acc):
            inner(acc, index - 1)

    inner(goal, len(instructions) - 1)
    return solutions


def run_reverse_instructions(goal: int, instructions: list[instruction_t]):

    curr_accs: set[int] = {goal}
    prev_accs: set[int] = set()
    for index, (operation, predicate) in enumerate(instructions[::-1]):
        print(f"Instruction {index}/{len(instructions)}, size {len(curr_accs)}")

        for acc in curr_accs:
            prev = operation(acc)
            if predicate(prev):
                prev_accs.add(prev)

            if not predicate(acc):
                prev_accs.add(acc)

        # swap acc buffers
        curr_accs.clear()
        curr_accs, prev_accs = prev_accs, curr_accs

    return curr_accs


def main():

    raw_instructions = read_datas()
    instructions = parse_instructions(raw_instructions)

    location_id = run_instructions(2026, instructions)
    print(location_id)

    reverse_instructions = parse_reverse_instructions(raw_instructions)
    # location_ids = run_reverse_instructions(2026, reverse_instructions)
    location_ids = run_reverse_instructions_dfs(2026, reverse_instructions)
    print(len(location_ids))


main()
