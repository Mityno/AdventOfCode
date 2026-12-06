import sys
from collections import deque

import networkx
import pygraphviz as pgv


def visualize_graph(
    graph: "networkx.Graph[int]",
    filename: str,
) -> None:
    """Visualize a graph using Graphviz.

    :param graph: Graph whose nodes and edges should be rendered.
    :param filename: Destination image path, or the default image path when omitted.
    """

    A: pgv.AGraph = pgv.AGraph()

    # Add nodes
    for node in graph.nodes:
        fillcolor = "red" if node in {1, 2, 3, 2026} else "white"
        A.add_node(node, fillcolor=fillcolor, style="filled")

    # Add edges
    for src, dst in graph.edges():
        A.add_edge(src, dst)

    # Optional prog=\['neato'|'dot'|'twopi'|'circo'|'fdp'|'nop'\]
    A.layout(prog="neato")
    A.draw(filename)


def read_datas():
    connections: list[tuple[int, tuple[int, ...]]] = [
        (int(left), tuple(map(int, right.split(","))))
        for left, right in map(lambda s: s.split("-"), sys.stdin.readlines())
    ]
    return connections


def get_center(connections: list[tuple[int, tuple[int, ...]]]) -> int:

    mapping: dict[int, list[int]] = {}
    corners: set[int] = set()
    graph: networkx.Graph[int] = networkx.Graph()

    for left, rights in connections:
        for other in rights:
            mapping.setdefault(left, []).append(other)
            mapping.setdefault(other, []).append(left)
            graph.add_edge(left, other)

    visualize_graph(graph, "graph.pdf")

    for node, neighbors in mapping.items():
        if len(neighbors) == 2:
            corners.add(node)

    dist = {node: float("inf") for node in mapping}
    pred = {node: node for node in mapping}
    for node in corners:
        dist[node] = 0

    curr = deque(corners)
    curr_set: set[int] = set(curr)
    seen: set[int] = set()

    while curr:
        node = curr.popleft()
        seen.add(node)
        curr_set.remove(node)

        neighbors = mapping[node]

        for other in neighbors:
            if dist[node] + 1 <= dist[other]:
                dist[other] = dist[node] + 1
                pred[other] = node

            if other not in seen and other not in curr_set:
                curr.append(other)
                curr_set.add(other)

    print(*(dist[i] for i in range(1, 4)))
    # print(pred)
    return max(dist, key=lambda n: dist[n])


def main():

    connections = read_datas()
    print(get_center(connections))


main()
