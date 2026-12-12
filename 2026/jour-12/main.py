from collections import defaultdict
import sys


def read_datas():
    input = sys.stdin.read()
    rooms = input.split("\n\n\n")
    names: list[str] = []
    recursive_dict: dict[str, list[list[str]]] = {}
    mundane_dict: dict[str, list[list[str]]] = {}
    for room in rooms:
        text, recursive_str, mundane_str = room.split("\n\n")
        _, name, *_ = text.split('"')
        recursive = list(map(list, map(str.strip, recursive_str.split())))
        mundane = list(map(list, map(str.strip, mundane_str.split())))
        names.append(name)
        recursive_dict[name] = recursive
        mundane_dict[name] = mundane

    return names, recursive_dict, mundane_dict


pos_t = tuple[int, int]


def norm1(xa: int, ya: int, xb: int, yb: int):
    base_dist = abs(xa - xb) + abs(ya - yb)
    return base_dist


def heuristic(curr: pos_t, target: pos_t):
    return norm1(*curr, *target)


def update_other(source, dest, dist):
    if dist[source] + 1 < dist.get(dest, float("inf")):
        dist[dest] = dist[source] + 1
        return True
    return False


# def update_other[T](source: T, dest: T, dist: dict[T, int]):
#     if dist[source] + 1 < dist.get(dest, float("inf")):
#         dist[dest] = dist[source] + 1
#         return True
#     return False


def a_star(start: pos_t, targets: set[pos_t], neighbors: dict[pos_t, list[pos_t]]):

    dist: dict[pos_t, int] = {}
    dist[start] = 0

    remaining = {start}
    seen = remaining.copy()

    found = False
    while remaining:
        curr = min(
            remaining,
            key=lambda p: dist.get(p, float("inf"))
            + min(heuristic(p, t) for t in targets),
        )
        remaining.remove(curr)
        seen.add(curr)

        if curr in targets:
            found = True
            break

        for other in neighbors[curr]:
            if update_other(curr, other, dist):
                remaining.add(other)

    return dist, found


def generate_neighbors(
    map: list[list[str]], neighbors: dict[pos_t, list[pos_t]], base_x: int, base_y: int
):
    n = len(map)
    for y in range(n):
        for x in range(n):
            if y > 0 and map[y - 1][x] == ".":
                neighbors[(base_x + x, base_y + y)].append((base_x + x, base_y + y - 1))
            if y < n - 1 and map[y + 1][x] == ".":
                neighbors[(base_x + x, base_y + y)].append((base_x + x, base_y + y + 1))
            if x > 0 and map[y][x - 1] == ".":
                neighbors[(base_x + x, base_y + y)].append((base_x + x - 1, base_y + y))
            if x < n - 1 and map[y][x + 1] == ".":
                neighbors[(base_x + x, base_y + y)].append((base_x + x + 1, base_y + y))


def generate_neighbors_rec(
    name: str,
    recursive_dict: dict[str, list[list[str]]],
    mundane_dict: dict[str, list[list[str]]],
    neighbors: dict[pos_t, list[pos_t]],
    k: int = 8,
    base_x: int = 0,
    base_y: int = 0,
):
    if k == 0:
        generate_neighbors(mundane_dict[name], neighbors, base_x, base_y)
        return

    curr_map = recursive_dict[name]
    n = len(curr_map)
    for y in range(n):
        for x in range(n):
            sub_name = curr_map[y][x]
            generate_neighbors_rec(
                sub_name,
                recursive_dict,
                mundane_dict,
                neighbors,
                k - 1,
                base_x + 5**k * x,
                base_y + 5**k * y,
            )
            if y > 0:
                # connect up
                up_x = base_x + x * 5 + 2
                up_y = base_y + y * 5
                neighbors[(up_x, up_y)].append((up_x, up_y - 1))
            if y < n - 1:
                # connect down
                down_x = base_x + x * 5 + 2
                down_y = base_y + y * 5 + 4
                neighbors[(down_x, down_y)].append((down_x, down_y + 1))
            if x > 0:
                # connect left
                left_x = base_x + x * 5
                left_y = base_y + y * 5 + 2
                neighbors[(left_x, left_y)].append((left_x - 1, left_y))
            if x < n - 1:
                # connect right
                right_x = base_x + x * 5 + 4
                right_y = base_y + y * 5 + 2
                neighbors[(right_x, right_y)].append((right_x + 1, right_y))


def generate_full_map(
    names: list[str],
    recursive_dict: dict[str, list[str]],
    mundane_dict: dict[str, list[str]],
    k: int = 8,
):

    curr_map = list(map(list, recursive_dict["T"]))
    factor = len(curr_map)
    for curr_depth in range(k):
        n = len(curr_map)
        new_map: list[list[str]] = [[] for _ in range(n * factor)]
        for y in range(n):
            for x in range(n):
                if curr_depth == k - 1:
                    in_map = mundane_dict[curr_map[y][x]]
                else:
                    in_map = recursive_dict[curr_map[y][x]]

                for line_idx, line in enumerate(in_map):
                    new_map[y * factor + line_idx].extend(line)

        curr_map = new_map

    return curr_map


def find_shortest_leftright_path(map: list[list[str]]):

    n = len(map)

    # Build neighbors
    neighbors: dict[pos_t, set[pos_t]] = {}
    for y in range(n):
        for x in range(n):
            if y > 0 and map[y - 1][x] == ".":
                neighbors.setdefault((x, y), set()).add((x, y - 1))
            if y < n - 1 and map[y + 1][x] == ".":
                neighbors.setdefault((x, y), set()).add((x, y + 1))
            if x > 0 and map[y][x - 1] == ".":
                neighbors.setdefault((x, y), set()).add((x - 1, y))
            if x < n - 1 and map[y][x + 1] == ".":
                neighbors.setdefault((x, y), set()).add((x + 1, y))

    starts: set[pos_t] = set()
    targets: set[pos_t] = set()
    for y in range(n):
        if map[y][0] == ".":
            starts.add((0, y))
        if map[y][-1] == ".":
            targets.add((n - 1, y))

    min_dist = n**2
    for start in starts:
        dist, found = a_star(start, targets, neighbors)
        if found:
            min_dist = min(min_dist, min(dist.get(t, n**2) for t in targets))

    return min_dist


def main():

    names, recursive_dict, mundane_dict = read_datas()
    # final_map = generate_full_map(names, recursive_dict, mundane_dict, 5)
    # print(*map("".join, final_map), sep="\n")
    # print(len(final_map), flush=True)

    neighbors: dict[pos_t, list[pos_t]] = defaultdict(list)
    generate_neighbors_rec("T", recursive_dict, mundane_dict, neighbors, 2)
    print(len(neighbors))
    # print(neighbors[(6, 12)])
    exit()

    # dist = find_shortest_leftright_path(final_map)
    # print(dist)


main()
