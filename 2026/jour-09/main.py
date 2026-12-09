import sys


def read_datas() -> list[str]:
    board = list(map(str.strip, sys.stdin.readlines()))
    return board


pos_t = tuple[int, int]


def repair_board(board: list[str]) -> list[str]:
    n = len(board)
    broken_traces = [(x, y) for x in range(n) for y in range(n) if board[y][x] == "."]
    # up down left right
    traces_neighbors = {(x, y): [0, 0, 0, 0] for (x, y) in broken_traces}

    for x, y in broken_traces:
        if y > 0 and board[y - 1][x] in "F7|":
            traces_neighbors[(x, y)][0] = 1
        elif y == 0 or board[y - 1][x] in "LJ#-":
            traces_neighbors[(x, y)][0] = -1

        if y < n - 1 and board[y + 1][x] in "LJ|":
            traces_neighbors[(x, y)][1] = 1
        elif y == n - 1 or board[y + 1][x] in "F7#-":
            traces_neighbors[(x, y)][1] = -1

        if x > 0 and board[y][x - 1] in "FL-":
            traces_neighbors[(x, y)][2] = 1
        elif x == 0 or board[y][x - 1] in "7J#|":
            traces_neighbors[(x, y)][2] = -1

        if x < n - 1 and board[y][x + 1] in "7J-":
            traces_neighbors[(x, y)][3] = 1
        elif x == n - 1 or board[y][x + 1] in "FL#|":
            traces_neighbors[(x, y)][3] = -1

    new_board = [list(line) for line in board]
    changed = True
    while changed:
        changed = False

        have_solution: set[pos_t] = set()
        for (x, y), neighbors in traces_neighbors.items():
            assert neighbors.count(1) <= 2
            assert neighbors.count(-1) <= 2

            if neighbors.count(1) == 2 or neighbors.count(-1) == 2:
                have_solution.add((x, y))

        if have_solution:
            changed = True

        for x, y in have_solution:
            neighbors = traces_neighbors.pop((x, y))
            match neighbors:
                case [1, 1, _, _] | [_, _, -1, -1]:
                    letter = "|"
                case [_, _, 1, 1] | [-1, -1, _, _]:
                    letter = "-"
                case [1, _, 1, _] | [_, -1, _, -1]:
                    letter = "J"
                case [1, _, _, 1] | [_, -1, -1, _]:
                    letter = "L"
                case [_, 1, 1, _] | [-1, _, _, -1]:
                    letter = "7"
                case [_, 1, _, 1] | [-1, _, -1, _]:
                    letter = "F"
                case _:
                    raise ValueError(
                        f"could not find appropriate letter for neighbors {neighbors}"
                    )

            if y > 0:
                up = (x, y - 1)
                if up in traces_neighbors:
                    traces_neighbors[up][1] = 1 if letter in "LJ|" else -1
            if y < n - 1:
                down = (x, y + 1)
                if down in traces_neighbors:
                    traces_neighbors[down][0] = 1 if letter in "F7|" else -1
            if x > 0:
                left = (x - 1, y)
                if left in traces_neighbors:
                    traces_neighbors[left][3] = 1 if letter in "7J-" else -1
            if x < n - 1:
                right = (x + 1, y)
                if right in traces_neighbors:
                    traces_neighbors[right][2] = 1 if letter in "FL-" else -1
            new_board[y][x] = letter

    board = list(map("".join, new_board))
    return board


TIME_COST = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


def compute_print_time(board: list[str]) -> int:

    time = 0

    for y in range(len(board)):
        for x in range(len(board)):
            pos_factor = 1 + y + x * 1000
            trace_cost = TIME_COST.get(board[y][x], 0)
            time += trace_cost * pos_factor

    return time


def main():

    board = read_datas()

    fixed_board = repair_board(board)
    cost = compute_print_time(fixed_board)
    print(cost)


main()
