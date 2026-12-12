import math
from api import file, graph, P, PDict

def get_grids() -> list[PDict[str]]:
	return [
		PDict.from_lines(s)
		for s in file.segments('2026/10_ex')
	]

def get_distances_to_any_target(g: PDict[str]) -> dict[P, int]:
	path_points = g.by_values('.S@')
	return {
		p: int(cost)
		for target in g.by_value('S')
		for p, (cost, _) in graph.dijkstra_to_all(
			start=target,
			neighbors=lambda p: p.neighbors(within=path_points),
		).items()
	}

def get_min_broadcast_moves_for_on_all_targets(g: PDict[str]) -> int:
	dist_by_p = get_distances_to_any_target(g)
	path_points = g.by_values('.S@')
	cost, _ = graph.dijkstra(
		start = tuple(g.by_value('@')),
		end=lambda robots: all(g[r] == 'S' for r in robots),
		neighbors=lambda robots: {
			tuple(
				r + dr if r + dr in path_points else r
				for r in robots
			)
			for dr in P.NSWE()
		},
		min_cost_to_end=lambda robots: max(dist_by_p[r] for r in robots),
		#status_str_fn=lambda robots: g.draw_set(set(robots), 'X').to_str_2d(),
		#status_print_after_n_vertices=100,
	)
	return int(cost)

def test_first():
	gs = get_grids()
	assert 48384 == math.prod(
		sum(
			dist_by_p[r]
			for r in g.by_value('@')
		)
		for g in gs
		for dist_by_p in [get_distances_to_any_target(g)]
	)

def test_second():
	gs = get_grids()
	assert 11424 == math.prod(
		get_min_broadcast_moves_for_on_all_targets(g)
		for g in gs
	)