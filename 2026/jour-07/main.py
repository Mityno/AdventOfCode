import re
import sys

import networkx
import pygraphviz as pgv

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
    for node, attr in graph.nodes(data=True):
        fillcolor = "red" if node in {"X", "SHOVEL", "HMVF"} else "white"
        fillcolor = "yellow" if attr.get("has_pos") else fillcolor
        A.add_node(node, fillcolor=fillcolor, style="filled")

    # Add edges
    for src, dst in graph.edges():
        A.add_edge(src, dst)

    # Optional prog=\['neato'|'dot'|'twopi'|'circo'|'fdp'|'nop'\]
    A.layout()
    A.draw(filename)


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
        return (x + dx, y + dy)

    if name in between:
        a, b = between[name]
        xa, ya = get_location(a, locations, shifts, between)
        xb, yb = get_location(b, locations, shifts, between)
        x = (xa + xb) // 2
        y = (ya + yb) // 2
        return x, y

    raise ValueError(f"name {name} not in known locations")


def find_shovel(
    locations: dict[str, pos_t],
    shifts: dict[str, tuple[str, pos_t]],
    between: dict[str, tuple[str, str]],
):

    return get_location("SHOVEL", locations, shifts, between)


def make_graph(
    locations: dict[str, pos_t],
    shifts: dict[str, tuple[str, pos_t]],
    between: dict[str, tuple[str, str]],
):

    graph: networkx.DiGraph[str] = networkx.DiGraph()

    for node in locations:
        graph.add_node(node, has_pos=True)

    for new_node, (other_node, _) in shifts.items():
        _ = graph.add_edge(other_node, new_node)

    for new_node, (a, b) in between.items():
        _ = graph.add_edge(a, new_node)
        _ = graph.add_edge(b, new_node)

    return graph


def main():

    lines = read_datas()
    locations, shifts, between = parse_lines(lines)

    x, y = get_location("SHOVEL", locations, shifts, between)
    print(f"{x},{y}")

    graph = make_graph(locations, shifts, between)
    visualize_graph(graph, "graph.pdf")

    x, y = get_location("X", locations, shifts, between)
    print(f"{x},{y}")


main()
