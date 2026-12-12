import heapq
import math
from typing import Callable, Iterable, Mapping, TypeVar
import itertools as it
from collections import defaultdict

Vertix = TypeVar('Vertix')

# DIJKSTRA

# Costs are measured by ints, unless the edge cost function returns floats.
# Also, unreachable vertices have costs of math.inf (float).

def __dijkstra_start_todos(start: Vertix | set[Vertix]) \
		-> list[tuple[int | float, Vertix, list[Vertix]]]:
	if not isinstance(start, set):
		start = {start}
	return [(0, s, [s]) for s in start]

def __dijkstra_start_todos_w_prio(start: Vertix | set[Vertix]) \
		-> list[tuple[int | float, int | float, Vertix, list[Vertix]]]:
	if not isinstance(start, set):
		start = {start}
	return [(0, 0, s, [s]) for s in start]

def dijkstra(start: Vertix | set[Vertix],
		end: Vertix | Callable[[Vertix], bool],
		neighbors: Callable[[Vertix], Iterable[Vertix] | Mapping[Vertix, int | float]],
		*,
		edge_cost: Callable[[Vertix, Vertix], int | float] = lambda *_: 1,
		is_path_prefix_legit: Callable[[list[Vertix]], bool] = lambda *_: True,
		min_cost_to_end: Callable[[Vertix], int | float] = lambda _: 0,
		status_str_fn: Callable[[Vertix], str] = lambda _: '',
		status_print_after_n_vertices: int | None = None) \
		-> tuple[int | float, list[Vertix]]:
	"""
	Find the shortest path from the start vertex (or set of start vertices) to the end vertex
	(or any vertex satisfying the end function).

	Parameters:
	- start: The starting vertex or set of starting vertices.
	- end: The target vertex or a function that returns True for the target vertex.
	- neighbors: A function that returns the neighboring vertices (any iterable) for a given vertex,
	    dict can also be returned (then the neighbors are the keys and the values are the edge costs).
	    If a dict is returned, the edge_cost function will be ignored for those neighbors.
	- edge_cost: A function that returns the cost of moving from one vertex to another.
	- is_path_prefix_legit: A function that checks if the current path prefix is valid.
	- min_cost_to_end: A function that estimates the minimum cost from a vertex to the end.
	    ... used to implement A-star (but here guaranteed min cost to end)
	- status_str_fn: A function that returns a string representation of the vertex for status printing.
	- status_print_after_n_vertices: Print status after processing this many vertices.

	Returns:
	A tuple containing the total cost and the list of vertices representing the path.
	"""
	end_fn = end if callable(end) else lambda v: v == end
	todos = __dijkstra_start_todos_w_prio(start)
	seen = set()
	vertices_processed = 0
	while todos:
		min_result_cost, cost, vertix, path = heapq.heappop(todos)
		if end_fn(vertix):
			return (cost, path)
		if vertix not in seen and is_path_prefix_legit(path):
			seen.add(vertix)
			vertices_processed += 1
			if status_print_after_n_vertices is not None and \
					vertices_processed % status_print_after_n_vertices == 0:
				print(f'Min result cost: {min_result_cost}  |  Cost: {cost}  ' + \
				    '|  Vertices:', vertices_processed)
				print(status_str_fn(vertix))
			cost_by_neighbor = neighbors(vertix)
			if not isinstance(cost_by_neighbor, Mapping):
				cost_by_neighbor = {n: edge_cost(vertix, n) for n in cost_by_neighbor}
			for neighborVertix, edge_cost_value in cost_by_neighbor.items():
				next_cost = cost + edge_cost_value
				heapq.heappush(todos, (
					next_cost + min_cost_to_end(neighborVertix),
					next_cost,
					neighborVertix,
					[*path, neighborVertix]
				))
	return (math.inf, [])

def dijkstra_to_all(start: Vertix | set[Vertix],
		neighbors: Callable[[Vertix], Iterable[Vertix] | Mapping[Vertix, int | float]],
		*,
		edge_cost: Callable[[Vertix, Vertix], int | float] = lambda *_: 1,
		is_path_prefix_legit: Callable[[list[Vertix]], bool] = lambda *_: True,
		max_costs: float = math.inf) \
		-> dict[Vertix, tuple[int | float, list[Vertix]]]:
	"""
	Find the shortest paths from the start vertex (or set of start vertices) to all reachable vertices.

	Parameters:
	- start: The starting vertex or set of starting vertices.
	- neighbors: A function that returns the neighboring vertices (any iterable) for a given vertex,
	    dict can also be returned (then the neighbors are the keys and the values are the edge costs).
	    If a dict is returned, the edge_cost function will be ignored for those neighbors.
	- edge_cost: A function that returns the cost of moving from one vertex to another.
	- is_path_prefix_legit: A function that checks if the current path prefix is valid.
	- max_costs: The maximum allowed cost for a path to be considered.

	Returns:
	A dictionary mapping each reachable vertex to a tuple containing the total cost
	and the list of vertices representing the path.
	"""
	todos = __dijkstra_start_todos(start)
	seen = set()
	result = defaultdict(lambda: (math.inf, []))
	while todos:
		cost, vertix, path = heapq.heappop(todos)
		if vertix not in seen and is_path_prefix_legit(path) and cost <= max_costs:
			result[vertix] = (cost, path)
			seen.add(vertix)
			cost_by_neighbor = neighbors(vertix)
			if not isinstance(cost_by_neighbor, Mapping):
				cost_by_neighbor = {n: edge_cost(vertix, n) for n in cost_by_neighbor}
			for neighborVertix, edge_cost_value in cost_by_neighbor.items():
				next_cost = cost + edge_cost_value
				heapq.heappush(todos, (
					next_cost,
					neighborVertix,
					[*path, neighborVertix]
				))
	return result

def dijkstra_all_to_all(vertices: list[Vertix],
			get_neighbors: Callable[[Vertix], Iterable[Vertix] | Mapping[Vertix, int | float]],
			get_edge_cost: Callable[[Vertix, Vertix], int | float] = lambda *_: 1
		) -> dict[tuple[Vertix, Vertix], tuple[int | float, list[Vertix] | None]]:
	"""
	Find the shortest paths from all to all.

	get_neighbors may also return a dict (neighbors as keys, edge costs as values);
	then get_edge_cost is ignored for those neighbors.

	modified Floyd–Warshall, O(n^3) - scales badly
	"""
	vertix_pairs = set(it.product(vertices, repeat=2))
	distance = {(v1, v2): math.inf if v1 != v2 else 0 for v1, v2 in vertix_pairs}
	next_step_on_path = {(v1, v2): v1 if v1 == v2 else None for v1, v2 in vertix_pairs}
	for v1 in vertices:
		cost_by_neighbor = get_neighbors(v1)
		if not isinstance(cost_by_neighbor, Mapping):
			cost_by_neighbor = {v2: get_edge_cost(v1, v2) for v2 in cost_by_neighbor}
		for v2, edge_cost_value in cost_by_neighbor.items():
			distance[(v1, v2)] = edge_cost_value
			next_step_on_path[(v1, v2)] = v2
	for connector in vertices:
		for v1, v2 in vertix_pairs:
			d_by_connector = distance[v1, connector] + distance[connector, v2]
			if distance[v1, v2] > d_by_connector:
				distance[v1, v2] = d_by_connector
				next_step_on_path[(v1, v2)] = next_step_on_path[(v1, connector)]
	path_w_start_end = {}
	for v1, v2 in vertix_pairs:
		path = [v1]
		curr_v = v1
		while curr_v != v2 and curr_v and next_step_on_path[(curr_v, v2)] is not None:
			curr_v = next_step_on_path[(curr_v, v2)]
			path += [curr_v]
		if curr_v == v2:
			path_w_start_end[(v1, v2)] = path if curr_v == v2 else None
	return {(v1, v2): (distance[(v1, v2)], path_w_start_end[(v1, v2)]) for v1, v2 in vertix_pairs}
