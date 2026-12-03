import math
import sys


def read_datas():
    map = list(sys.stdin.read().split())
    return map


def check_square(map: list[str], i: int, j: int, size: int):

    if map[i][j] != "#":
        return False
    elif map[i + size][j] != "#":
        return False
    elif map[i][j + size] != "#":
        return False
    elif map[i + size][j + size] != "#":
        return False

    return True


def count_tree_squares(map: list[str]) -> int:

    count = 0
    for i, line in enumerate(map):
        for j, col in enumerate(line):
            max_size = min(len(line) - j, len(map) - i)
            for size in range(1, max_size):
                count += check_square(map, i, j, size)

    return count


def count_single_square_with_rotations(map: list[str], i: int, j: int, size: int):

    # rotation_offsets = [
    #     (
    #         (0, 0),
    #         (0, 0),
    #         (0, 0),
    #         (0, 0),
    #     ),
    #     (
    #         (0, 0),
    #         (1, -1),
    #         (0, -1),
    #         (-1, 1),
    #     ),
    #     (
    #         (0, 0),
    #         (2, -2),
    #         (0, 0),
    #         (-2, 2),
    #     ),
    #     (
    #         (0, 0),
    #         (1, -1),
    #         (0, -1),
    #         (-1, 1),
    #     ),
    # ]

    if map[i][j] != "#":
        return False

    base_positions = (
        (i, j),
        (i + size, j),
        (i, j + size),
        (i + size, j + size),
    )

    # rotations = range(0, 90)
    rotations = [45]
    print("ij", i, j, size)
    count = 0
    for angle in rotations:

        valid = True
        for x, y in base_positions:
            dist = math.sqrt((i - x) ** 2 + (j - y) ** 2)
            xp = dist * math.cos(math.radians(angle))
            yp = dist * math.cos(math.radians(angle))

            rotated_x = x + (dist - xp)
            rotated_y = y - (dist - yp)

            if rotated_x.is_integer():
                rotated_x = int(rotated_x)
            else:
                valid = False
                break

            if rotated_y.is_integer():
                rotated_y = int(rotated_y)
            else:
                valid = False
                break

            if rotated_x >= len(map) or rotated_y >= len(map):
                print("oob", angle)
                valid = False
                break

            print(x, y, angle)

            if map[rotated_x][rotated_y] != "#":
                print("invalid")
                valid = False
                break

        count += valid

    print("ret", count)
    return count


def count_tree_squares_with_rotations(map: list[str]) -> int:
    count = 0
    for i, line in enumerate(map):
        for j, col in enumerate(line):
            max_size = min(len(line) - j, len(map) - i)
            for size in range(1, max_size):
                count += count_single_square_with_rotations(map, i, j, size)

    return count


def main():

    map = read_datas()
    tree_square_count = count_tree_squares(map)
    print(tree_square_count)

    tree_square_count = count_tree_squares_with_rotations(map)
    print(tree_square_count)


main()
