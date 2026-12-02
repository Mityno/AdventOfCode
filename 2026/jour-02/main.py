def read_datas():
    moves = [input(), input()]
    return moves


def dist_traveled(moves: str) -> int:
    ref_moves = "roygbv"
    moves_int = [ref_moves.index(m) for m in moves]
    return dist_traveled_(moves_int)


def dist_traveled_(moves: list[int]) -> int:
    dist = 0
    curr_pos = 0
    for target in moves:
        if target <= curr_pos:
            dist += 6
        dist += target - curr_pos
        curr_pos = target

    return dist


def find_max_dist(moves: str) -> int:
    ref_moves = "roygbv"
    moves_int = sorted(
        (ref_moves.index(m) for m in moves),
        key=lambda n: n if n != 0 else 6,
        reverse=True,
    )
    # print(moves_int)

    dist = dist_traveled_(moves_int)
    return dist


def main():

    moves = read_datas()
    print(dist_traveled(moves[0]))
    print(find_max_dist(moves[1]))


main()
