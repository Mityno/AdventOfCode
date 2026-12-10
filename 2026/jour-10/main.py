import sys
import time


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


def norm1(xa: int, ya: int, xb: int, yb: int, region: list[str]):
    base_dist = abs(xa - xb) + abs(ya - yb)
    if xa == xb:
        base_dist += 2 * sum(
            region[y][xa] == "#" for y in range(min(ya, yb), max(ya, yb))
        )
    elif ya == yb:
        base_dist += 2 * region[ya][min(xa, xb) : max(xa, xb)].count("#")
    return base_dist


def heuristic_nd(curr: tuple[pos_t, ...], target: tuple[pos_t, ...], region: list[str]):
    return max(
        norm1(xa, ya, xb, yb, region) for (xa, ya), (xb, yb) in zip(curr, target)
    )


def dijkstra_nd_step(
    n: int,
    target: tuple[pos_t, ...],
    neighbors: dict[pos_t, list[None | pos_t]],
    remaining: set[tuple[pos_t, ...]],
    dist: dict[tuple[pos_t, ...], int],
    region: list[str],
):
    curr_state = min(
        remaining,
        # key=lambda p: dist.get(p, float("inf")),
        key=lambda p: dist.get(p, float("inf")) + heuristic_nd(p, target, region),
    )
    remaining.remove(curr_state)

    # if curr_state == target:
    #     return curr_state

    none = (None,) * n

    for other in zip(*(neighbors[c] for c in curr_state)):
        if other == none:
            continue

        next_state = tuple(
            other[index] if other[index] is not None else curr_state[index]
            for index in range(n)
        )
        # while None in other:
        #     index = other.index(None)
        #     other[index] = curr_state[index]
        # next_state = tuple(other)

        if update_other(curr_state, next_state, dist):
            remaining.add(next_state)

    return curr_state


def dijkstra_nd(
    start: tuple[pos_t, ...],
    target: tuple[pos_t, ...],
    neighbors: dict[pos_t, list[None | pos_t]],
    region: list[str],
):

    n = len(start)

    dist_forward: dict[tuple[pos_t, ...], int] = {}
    dist_forward[start] = 0
    remaining_forward = {start}
    max_dist_forward = 0

    round = 0
    found = False
    curr_state: tuple[pos_t, ...] = ()
    bef = time.perf_counter()
    while not found and remaining_forward:
        round += 1
        curr_state = dijkstra_nd_step(
            n, target, neighbors, remaining_forward, dist_forward, region
        )
        if dist_forward[curr_state] > max_dist_forward:
            now = time.perf_counter()
            max_dist_forward = dist_forward[curr_state]
            print(
                "forw",
                max_dist_forward,
                round,
                heuristic_nd(curr_state, target, region),
                f"{round/(now-bef):6.1f} step/s",
                sep="\t",
            )

        # print(dist[curr_state])
        if curr_state == target:
            found = True
            break

    print(target)
    print(
        found,
        curr_state,
        start,
        target,
        len(neighbors),
        len(remaining_forward),
    )
    return dist_forward[target]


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
    dist = dijkstra_nd(start, target, neighbors, region)
    print(dist)
    return dist


def main():

    regions = read_datas()

    result = 1
    for region in regions:
        result *= count_instructions(region)
    print(result)

    result = 1
    for region_no, region in enumerate(regions[1:-3]):
        # for region_no, region in enumerate(regions):
        print(region_no)
        result *= count_broadcast_instructions(region)
    print(result)
    # 30
    # 24
    # 29
    # 70
    # 573


main()
