import re
import sys
import time

import networkx
import numpy
import pygraphviz as pgv
from matplotlib import pyplot as plt

RE_LOCATION = re.compile(r"(\w+) is at (\d+),(\d+)")
RE_SHIFT = re.compile(r"(\w+) is ([+-]\d+),([+-]\d+) from (\w+)")
RE_BETWEEN = re.compile(r"(\w+) is between (\w+) and (\w+)")

pos_t = tuple[int, int]


def visualize_graph(
    graph: "networkx.DiGraph[str]",
    filename: str,
) -> None:
    """Visualize a graph using Graphviz.

    :param graph: Graph whose nodes and edges should be rendered.
    :param filename: Destination image path, or the default image path when omitted.
    """

    A: pgv.AGraph = pgv.AGraph(directed=True)

    # Add nodes
    for node, attrs in graph.nodes(data=True):
        fillcolor = "red" if node in {"X", "SHOVEL", "HMVF"} else "white"
        fillcolor = "yellow" if attrs.get("has_pos") else fillcolor
        A.add_node(node, fillcolor=fillcolor, style="filled")

    # Add edges
    for src, dst, attrs in graph.edges(data=True):
        fillcolor = {"shift": "green", "between": "blue"}.get(
            attrs.get("type") or "", "black"
        )
        A.add_edge(
            src,
            dst,
            label=attrs.get("type"),
            labelfontsize=12,
            labelfloat=True,
            color=fillcolor,
            fillcolor=fillcolor,
            penwidth=0.5,
        )

    # Optional prog=\['neato'|'dot'|'twopi'|'circo'|'fdp'|'nop'\]
    # A.layout(prog="dot")
    A.layout(prog="neato")
    A.draw(filename)


def make_graph(
    locations: dict[str, pos_t],
    shifts: dict[str, list[tuple[str, pos_t]]],
    between: dict[str, list[tuple[str, str]]],
):

    graph: networkx.DiGraph[str] = networkx.DiGraph()

    for node in locations:
        graph.add_node(node, has_pos=True)

    for new_node, shift_lst in shifts.items():
        for other_node, _ in shift_lst:
            _ = graph.add_edge(other_node, new_node, type="shift")

    for new_node, between_lst in between.items():
        for a, b in between_lst:
            _ = graph.add_edge(a, new_node, type="between")
            _ = graph.add_edge(b, new_node, type="between")

    return graph


def read_datas():
    lines = sys.stdin.readlines()
    return lines


def parse_lines(lines: list[str]):

    locations: dict[str, pos_t] = {}
    shifts: dict[str, list[tuple[str, pos_t]]] = {}
    between: dict[str, list[tuple[str, str]]] = {}
    names: set[str] = set()

    for line in lines:
        if RE_LOCATION.match(line):
            name, x, y = RE_LOCATION.findall(line)[0]
            x, y = int(x), int(y)
            locations[name] = (x, y)
        elif RE_SHIFT.match(line):
            name, dx, dy, base = RE_SHIFT.findall(line)[0]
            dx, dy = int(dx), int(dy)
            shifts.setdefault(name, []).append((base, (dx, dy)))
            shifts.setdefault(base, []).append((name, (-dx, -dy)))
            names.add(base)
        elif RE_BETWEEN.match(line):
            name, a, b = RE_BETWEEN.findall(line)[0]
            between.setdefault(name, []).append((a, b))
            names.add(a)
            names.add(b)
        else:
            raise ValueError(f"could not parse line {line!r}")
        names.add(name)

    return locations, shifts, between, names


def get_location(
    name: str,
    locations: dict[str, pos_t],
    shifts: dict[str, list[tuple[str, pos_t]]],
    between: dict[str, list[tuple[str, str]]],
) -> pos_t:

    seen: set[str] = set()

    def inner(name: str) -> pos_t:
        if name in seen:
            raise ValueError

        seen.add(name)

        if name in locations:
            return locations[name]

        if name in shifts:
            for node, (dx, dy) in shifts[name]:
                try:
                    x, y = inner(node)
                except ValueError:
                    # print(f"INFO: could not find loc of node {node}")
                    continue
                pos = (x + dx, y + dy)
                locations[name] = pos
                return pos

        if name in between:
            for a, b in between[name]:
                try:
                    xa, ya = inner(a)
                except ValueError:
                    # print(f"INFO: could not find loc of node {a}")
                    continue
                try:
                    xb, yb = inner(b)
                except ValueError:
                    # print(f"INFO: could not find loc of node {b}")
                    continue
                x = (xa + xb) // 2
                y = (ya + yb) // 2
                locations[name] = (x, y)
                return x, y

        raise ValueError(f"name {name} not in known locations")

    return inner(name)


def extend_locations(
    locations: dict[str, pos_t],
    shifts: dict[str, list[tuple[str, pos_t]]],
    between: dict[str, list[tuple[str, str]]],
):

    changed = True
    while changed:
        old_found = len(locations)
        # Compute reversed shifts
        done = False
        while not done:
            done = True
            for node, shift_lst in shifts.items():
                for other_node, (dx, dy) in shift_lst:
                    if node in locations and other_node not in locations:
                        x, y = locations[node]
                        other_pos = (x - dx, y - dy)
                        locations[other_node] = other_pos
                        done = False

            for node, between_lst in between.items():
                for a, b in between_lst:
                    if node in locations and a in locations:
                        x, y = locations[node]
                        xa, ya = locations[a]
                        dx, dy = x - xa, y - ya
                        xb, yb = x + dx, y + dy
                        locations[b] = (xb, yb)

                    elif node in locations and b in locations:
                        x, y = locations[node]
                        xb, yb = locations[b]
                        dx, dy = x - xb, y - yb
                        xa, ya = x + dx, y + dy
                        locations[a] = (xa, ya)

        # Recompute locations
        not_found = 0
        for node in shifts.keys() | between.keys():
            try:
                _ = get_location(node, locations, shifts, between)
            except ValueError:
                not_found += 1

        new_found = len(locations)
        changed = old_found != new_found


def find_shovel(
    locations: dict[str, pos_t],
    shifts: dict[str, list[tuple[str, pos_t]]],
    between: dict[str, list[tuple[str, str]]],
):

    return get_location("SHOVEL", locations, shifts, between)


def solve_system(
    locations: dict[str, pos_t],
    shifts: dict[str, list[tuple[str, pos_t]]],
    between: dict[str, list[tuple[str, str]]],
    names: set[str],
):

    n_nodes = len(names)
    names_lst = sorted(names)
    name_to_idx = {name: index for index, name in enumerate(names_lst)}
    line_template = [0] * n_nodes * 2  # n (x, y) variables
    system_lines: list[list[int]] = []
    result_lines: list[int] = []

    for node, (x, y) in locations.items():
        index = name_to_idx[node]

        # x equation: x = x
        x_line = line_template.copy()
        x_line[2 * index] = 1
        system_lines.append(x_line)
        result_lines.append(x)

        # y equation: y = y
        y_line = line_template.copy()
        y_line[2 * index + 1] = 1
        system_lines.append(y_line)
        result_lines.append(y)

    for node, shift_lst in shifts.items():
        index = name_to_idx[node]
        for other_node, (dx, dy) in shift_lst:
            other_index = name_to_idx[other_node]

            # x equation: x - xp = dx
            x_line = line_template.copy()
            x_line[2 * index] = 1
            x_line[2 * other_index] = -1
            system_lines.append(x_line)
            result_lines.append(dx)

            # y equation: y - yp = dy
            y_line = line_template.copy()
            y_line[2 * index + 1] = 1
            y_line[2 * other_index + 1] = -1
            system_lines.append(y_line)
            result_lines.append(dy)

    for node, between_lst in between.items():
        index = name_to_idx[node]
        for node_a, node_b in between_lst:
            index_a = name_to_idx[node_a]
            index_b = name_to_idx[node_b]

            # x equation: 2*x - xa - xb = 0
            x_line = line_template.copy()
            x_line[2 * index] = 2
            x_line[2 * index_a] = -1
            x_line[2 * index_b] = -1
            system_lines.append(x_line)
            result_lines.append(0)

            # y equation: 2*y - ya - yb = 0
            y_line = line_template.copy()
            y_line[2 * index + 1] = 2
            y_line[2 * index_a + 1] = -1
            y_line[2 * index_b + 1] = -1
            system_lines.append(y_line)
            result_lines.append(0)

    system = numpy.array(system_lines)
    result = numpy.array(result_lines)
    print("system shape", system.shape)
    # print(result)

    bef = time.perf_counter()
    solution = numpy.linalg.lstsq(system, result)[0]
    aft = time.perf_counter()
    # print(solution)
    print(f"Solved system in {aft-bef:.3f}s")

    shovel_index = name_to_idx["SHOVEL"]
    x_index = name_to_idx["X"]
    print(
        "shovel",
        shovel_index,
        ",".join(
            str(round(f)) for f in solution[2 * shovel_index : 2 * shovel_index + 2]
        ),
    )
    print(
        "x",
        x_index,
        ",".join(str(round(f)) for f in solution[2 * x_index : 2 * x_index + 2]),
    )


def main():

    lines = read_datas()
    locations, shifts, between, names = parse_lines(lines)

    n = len(names)

    # for node in shifts.keys() | between.keys():
    #     try:
    #         _ = get_location(node, locations, shifts, between)
    #     except ValueError:
    #         pass
    # extend_locations(locations, shifts, between)
    # found = len(locations)
    # missing = n - found
    # print(f"Missing {missing}, found {found}/{n} nodes")

    # x, y = get_location("SHOVEL", locations, shifts, between)
    # print(f"{x},{y}")

    found = len(locations)
    missing = n - found
    print(f"Missing {missing}, found {found}/{n} nodes")

    # xs, ys = zip(*locations.values())
    # plt.scatter(xs, ys)
    # plt.gca().set_aspect("equal")
    # plt.show()

    solve_system(locations, shifts, between, names)

    # try:
    #     x, y = get_location("X", locations, shifts, between)
    #     print(f"{x},{y}")
    # except ValueError:
    #     print("Could not find X")
    #     pass
    #
    # found = len(locations)
    # missing = n - found
    #
    # print(f"Missing {missing}, found {found}/{n} nodes")

    # graph = make_graph(locations, shifts, between)
    # print(f"{graph.number_of_nodes()} nodes in the graph")
    # undirected_graph = graph.to_undirected()
    # descendants = networkx.descendants(graph, "X")
    # subgraph_nodes = [
    #     node
    #     for node in graph.nodes
    #     if networkx.has_path(undirected_graph, node, "X") and node not in descendants
    # ]
    # subgraph = graph.subgraph(subgraph_nodes)
    # visualize_graph(subgraph, "graph.pdf")


main()
