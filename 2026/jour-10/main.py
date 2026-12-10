import sys


def read_datas():
    regions: list[list[str]] = []
    curr_region: list[str] = []
    for line in map(str.strip, sys.stdin.readlines()):
        if line:
            curr_region.append(line.strip())
        else:
            regions.append(curr_region)
            curr_region = []
    regions.append(curr_region)
    return regions


pos_t = tuple[int, int]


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


def dijkstra(start: pos_t, target: pos_t, neighbors: dict[pos_t, list[None | pos_t]]):

    dist: dict[pos_t, int] = {}
    dist[start] = 0

    remaining = {start}
    seen = remaining.copy()

    found = False
    while not found:
        curr = min(remaining, key=lambda p: dist.get(p, float("inf")))
        if curr == target:
            found = True
        remaining.remove(curr)
        seen.add(curr)

        for other in neighbors[curr]:
            if other is None:
                continue

            if update_other(curr, other, dist):
                remaining.add(other)

    return dist


def norm1(xa: int, ya: int, xb: int, yb: int):
    return abs(xa - xb) + abs(ya - yb)


def heuristic_nd(curr: tuple[pos_t, ...], target: tuple[pos_t, ...]):
    return max(norm1(xa, ya, xb, yb) for (xa, ya), (xb, yb) in zip(curr, target))


def dijkstra_nd(
    start: tuple[pos_t, ...],
    target: tuple[pos_t, ...],
    neighbors: dict[pos_t, list[None | pos_t]],
):

    n = len(start)
    dist: dict[tuple[pos_t, ...], int] = {}
    dist[start] = 0

    remaining = {start}

    max_dist = 0
    round = 0
    while remaining:
        round += 1
        curr_state = min(
            remaining,
            # key=lambda p: dist.get(p, float("inf")),
            key=lambda p: dist.get(p, float("inf")) + heuristic_nd(p, target),
        )
        remaining.remove(curr_state)

        if dist[curr_state] > max_dist:
            max_dist = dist[curr_state]
            print(max_dist, round)

        # print(dist[curr_state])
        if curr_state == target:
            break

        for other in map(list, zip(*(neighbors[c] for c in curr_state))):
            # print(curr_state, other)
            if other == [None] * n:
                continue

            while None in other:
                index = other.index(None)
                other[index] = curr_state[index]
            # print(curr_state, other, "fixed")
            next_state = tuple(other)

            if update_other(curr_state, next_state, dist):
                remaining.add(next_state)

    return dist


def parse_region(region: list[str]):

    n, m = len(region), len(region[0])
    robots: list[pos_t] = []
    shelters: list[pos_t] = []
    neighbors: dict[pos_t, list[None | pos_t]] = {}

    for y in range(n):
        for x in range(m):
            match region[y][x]:
                case "#":
                    continue
                case "@":
                    robots.append((x, y))
                case "S":
                    shelters.append((x, y))
                case _:
                    pass

            neighbors[(x, y)] = [None] * 4
            if y > 0 and region[y - 1][x] != "#":
                neighbors[(x, y)][0] = (x, y - 1)
            if y < n - 1 and region[y + 1][x] != "#":
                neighbors[(x, y)][1] = (x, y + 1)
            if x > 0 and region[y][x - 1] != "#":
                neighbors[(x, y)][2] = (x - 1, y)
            if x < m - 1 and region[y][x + 1] != "#":
                neighbors[(x, y)][3] = (x + 1, y)
    return robots, shelters, neighbors


def count_instructions(region: list[str]) -> int:

    robots, shelters, neighbors = parse_region(region)

    dists_to_robot: list[int] = []
    for start, target in zip(robots, shelters):
        dist = dijkstra(start, target, neighbors)
        dists_to_robot.append(int(dist[target]))

    return sum(dists_to_robot)


def count_broadcast_instructions(region: list[str]) -> int:

    robots, shelters, neighbors = parse_region(region)

    start = tuple(robots)
    target = tuple(shelters)
    dists_to_robots = dijkstra_nd(start, target, neighbors)
    return dists_to_robots[target]


def main():

    regions = read_datas()

    result = 1
    for region in regions:
        result *= count_instructions(region)
    print(result)

    result = 1
    for region_no, region in enumerate(regions[2:-2][::-1]):
        print(region_no)
        result *= count_broadcast_instructions(region)
    print(result)
    # 30
    # >18
    # >23
    # 70
    # 573


main()
