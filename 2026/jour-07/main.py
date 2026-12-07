import re
import sys

import networkx
import pygraphviz as pgv
from matplotlib import pyplot as plt

RE_LOCATION = re.compile(r"(\w+) is at (\d+),(\d+)")
RE_SHIFT = re.compile(r"(\w+) is ([+-]\d+),([+-]\d+) from (\w+)")
RE_BETWEEN = re.compile(r"(\w+) is between (\w+) and (\w+)")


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
    A.layout()
    A.draw(filename)


def make_graph(
    locations: dict[str, pos_t],
    shifts: dict[str, tuple[str, pos_t]],
    between: dict[str, tuple[str, str]],
):

    graph: networkx.DiGraph[str] = networkx.DiGraph()

    for node in locations:
        graph.add_node(node, has_pos=True)

    for new_node, (other_node, _) in shifts.items():
        _ = graph.add_edge(other_node, new_node, type="shift")

    for new_node, (a, b) in between.items():
        _ = graph.add_edge(a, new_node, type="between")
        _ = graph.add_edge(b, new_node, type="between")

    return graph


def read_datas():
    lines = sys.stdin.readlines()
    return lines


pos_t = tuple[int, int]


def parse_lines(lines: list[str]):

    locations: dict[str, pos_t] = {}
    shifts: dict[str, tuple[str, pos_t]] = {}
    between: dict[str, tuple[str, str]] = {}

    for line in lines:
        if RE_LOCATION.match(line):
            name, x, y = RE_LOCATION.findall(line)[0]
            x, y = int(x), int(y)
            locations[name] = (x, y)
        elif RE_SHIFT.match(line):
            name, dx, dy, base = RE_SHIFT.findall(line)[0]
            dx, dy = int(dx), int(dy)
            shifts[name] = (base, (dx, dy))
        elif RE_BETWEEN.match(line):
            name, a, b = RE_BETWEEN.findall(line)[0]
            between[name] = (a, b)

    return locations, shifts, between


def get_location(
    name: str,
    locations: dict[str, pos_t],
    shifts: dict[str, tuple[str, pos_t]],
    between: dict[str, tuple[str, str]],
) -> pos_t:

    if name in locations:
        return locations[name]

    if name in shifts:
        node, (dx, dy) = shifts[name]
        x, y = get_location(node, locations, shifts, between)
        pos = (x + dx, y + dy)
        locations[name] = pos
        return pos

    if name in between:
        a, b = between[name]
        xa, ya = get_location(a, locations, shifts, between)
        xb, yb = get_location(b, locations, shifts, between)
        x = (xa + xb) // 2
        y = (ya + yb) // 2
        locations[name] = (x, y)
        return x, y

    raise ValueError(f"name {name} not in known locations")


def find_shovel(
    locations: dict[str, pos_t],
    shifts: dict[str, tuple[str, pos_t]],
    between: dict[str, tuple[str, str]],
):

    return get_location("SHOVEL", locations, shifts, between)


def main():

    lines = read_datas()
    locations, shifts, between = parse_lines(lines)

    x, y = get_location("SHOVEL", locations, shifts, between)
    print(f"{x},{y}")

    errors = 0
    for node in shifts.keys() | between.keys():
        try:
            _ = get_location(node, locations, shifts, between)
        except ValueError:
            errors += 1

    print(f"Got {errors} errors (/{len(lines)} nodes)")

    xs, ys = zip(*locations.values())
    plt.scatter(xs, ys)
    plt.gca().set_aspect("equal")
    plt.show()

    # graph = make_graph(locations, shifts, between)
    # visualize_graph(graph, "graph.pdf")
    #
    # x, y = get_location("X", locations, shifts, between)
    # print(f"{x},{y}")


main()
