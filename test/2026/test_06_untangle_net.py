from collections import deque
import z3

from api import file, parse, RSet, Tz3, z3result

def get_adj() -> RSet:
	inp = RSet.from_dictlist({
		k: v
		for k, *v in file.lines('2026/06', parse.uints)
	})
	return inp | inp.reverse()

def get_corners(adj: RSet) -> set[int]:
	return {k for k, vals in adj.items() if len(vals) == 2}

def get_distances_to_destinations(adj: RSet, start: int,
        destinations: set[int]) -> dict[int, int]:
	todo = deque([(start, 0)])
	seen = set()
	result = {}
	while todo:
		cur, dist = todo.popleft()
		if cur not in seen:
			seen.add(cur)
			if cur in destinations:
				result[cur] = dist
			todo.extend([(n, dist + 1) for n in adj[cur]])
	return result

def get_center() -> int:
	adj = get_adj()
	todo = deque(get_corners(adj))
	seen = set()
	while todo:
		cur = todo.popleft()
		if cur not in seen:
			seen.add(cur)
			if len(seen) == len(adj):
				return cur
			todo.extend(adj[cur])
	assert False

def get_coordinate(given: dict[int, tuple[int, int]],
		target: int) -> tuple[int, int]:
	adj = get_adj()
	corners = get_corners(adj)
	corner_dists_by_id = {
		i: get_distances_to_destinations(adj, i, corners)
		for i in [target, *given.keys()]
	}
	s = z3.Solver()
	z_target = tuple(z3.Ints(f'x{target} y{target}'))
	points = {target: z_target, **given}
	for cr in corners:
		cx, cy = z3.Ints(f'x{cr} y{cr}')
		for i, (xi, yi) in points.items():
			s.add(Tz3.abs(cx - xi) + Tz3.abs(cy - yi) == corner_dists_by_id[i][cr])
	result = z3result.next_int_tuple(s, z_target)
	assert result, 'no solution'
	assert s.check() == z3.unsat, 'ambiguous'
	assert len(result) == 2
	return result

def test_first():
	assert 972 == get_center()

def test_second():
	x, y = get_coordinate(
		given = {1: (47, 30), 2: (29, 59), 3: (56, 35)},
		target = 2026
	)
	assert '36,53' == f'{x},{y}'
