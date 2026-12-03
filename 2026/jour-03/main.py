import sys
import numpy


def read_datas():
    map = list(sys.stdin.read().split())
    return map


def check_square(map: list[str], i: int, j: int, size: int):

    return not (
        map[i][j] != "#"
        or map[i + size][j] != "#"
        or map[i][j + size] != "#"
        or map[i + size][j + size] != "#"
    )


def count_tree_squares(map: list[str]) -> int:

    count = 0
    for i, line in enumerate(map):
        for j, col in enumerate(line):
            max_size = min(len(line) - j, len(map) - i)
            for size in range(1, max_size):
                count += check_square(map, i, j, size)

    return count


def count_tree_squares_with_rotations(tree_map: list[str]) -> int:
    n = len(tree_map)
    count = 0
    for i in range(n):
        for j in range(n):
            if tree_map[i][j] != "#":
                continue
            for x in range(i + 1, n):
                for y in range(j, n):
                    if (x == i and y == j) or tree_map[x][y] != "#":
                        continue

                    # we have 2 coords
                    # check if the other 2 square corners also have trees
                    delta_i = x - i
                    delta_j = y - j

                    bot_right = (i - delta_j, j + delta_i)
                    bot_left = (x - delta_j, y + delta_i)

                    valid = True
                    for a, b in (bot_right, bot_left):
                        if not (0 <= a < len(tree_map) and 0 <= b < len(tree_map)):
                            valid = False
                            break

                        if tree_map[a][b] != "#":
                            valid = False
                            break

                    if valid:
                        count += 1
    return count


def main():

    map = read_datas()
    tree_square_count1 = count_tree_squares(map)
    print(tree_square_count1)

    tree_square_count2 = count_tree_squares_with_rotations(map)
    print(tree_square_count2)


main()
