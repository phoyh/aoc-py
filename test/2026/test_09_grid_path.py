from api import file, P, PDict
N, S, W, E = P.NSWE()
O = P.O()

CONNECTIONS_OUT = {
	'-': {W, E},
	'|': {N, S},
	'F': {E, S},
	'L': {N, E},
	'J': {N, W},
	'7': {S, W},
}

CONNECTIONS_IN = {
	k: {-d for d in v}
	for k, v in CONNECTIONS_OUT.items()
}

COST_PER_CHAR = {
	'|': 2,
	'-': 3,
	'F': 5,
	'7': 7,
	'L': 11,
	'J': 13,
}

def calc_cost(g: PDict) -> int:
	return sum(
		(1 + p[0] * 1000 + p[1]) * COST_PER_CHAR[g[p]]
		for p in g
		if g[p] in COST_PER_CHAR
	)

def get_start_grid() -> PDict:
	lines = file.lines('2026/09')
	return PDict.from_lines(lines)

def amend_locally(g: PDict):
	did_something = True
	while did_something:
		did_something = False
		damaged = g.by_value('.')
		for p in damaged:
			# not just from damaged to get the most current constraints
			damaged_neighbors = {n for n in p.neighbors(within=g) if g[n] == '.'}
			to_connect_to = {
				n for n in p.neighbors(within=g)
				if g[n] in CONNECTIONS_IN and n - p in CONNECTIONS_IN[g[n]]
			}
			if len(to_connect_to) < 2:
				to_connect_to |= damaged_neighbors
			if len(to_connect_to) == 2:
				connection = next(
					c for c, connector_outs in CONNECTIONS_OUT.items()
					if all(n - p in connector_outs for n in to_connect_to)
				)
				g[p] = connection
				did_something = True

def find_full_solution(g: PDict):
	"""
	Exhaustive backtracking: correct, but exponential in the worst case
	(Hamiltonian cycle on grid graphs is NP-complete).
	Recursion depth = loop length, so in practice limited to small boards
	(solves the examples, not the real input).
	The real input is solvable without guessing by polynomial deduction:
	each cell has exactly two connections, and no connection may close
	a loop that doesn't cover every cell.
	"""
	assert g[O] == 'F' # (0,0) is singled out as starting point
	to_traverse_len = sum(c != '#' for c in g.values())
	seen = {O}
	def try_it(last_pos: P, dr: P) -> bool:
		pos = last_pos + dr
		if pos == O and len(seen) == to_traverse_len:
			return True
		if pos in seen or pos not in g or g[pos] == '#':
			return False
		if g[pos] == '.':
			seen.add(pos)
			next_steps = []
			# where one destionation demands an incoming connection from here
			# only go into that direction
			for c, in_dirs in CONNECTIONS_IN.items():
				if dr in in_dirs:
					next_direction = next(-d for d in in_dirs if d != dr)
					np = pos + next_direction
					is_expecting_connection = np in g and g[np] in CONNECTIONS_IN \
						and next_direction in CONNECTIONS_IN[g[np]]
					next_steps.append((is_expecting_connection, pos, next_direction, c))
			next_steps.sort(reverse=True)
			if len(next_steps) > 1 and next_steps[0][0] and not next_steps[1][0]:
				next_steps = next_steps[0:1]
			for _, pos, next_direction, c in next_steps:
				g[pos] = c
				res = try_it(pos, next_direction)
				if res:
					return True
			seen.remove(pos)
			g[pos] = '.'
			return False
		if dr not in CONNECTIONS_IN[g[pos]]:
			return False
		forced_next_direction = next(d for d in CONNECTIONS_OUT[g[pos]] if d != -dr)
		seen.add(pos)
		res = try_it(pos, forced_next_direction)
		if res:
			return True
		seen.remove(pos)
		return False
	r = try_it(O, E)
	assert r

def test_first():
	g = get_start_grid()
	amend_locally(g)
	assert 290521 == calc_cost(g)

def test_second():
	g = get_start_grid()
	amend_locally(g)
	find_full_solution(g)
	assert 662985 == calc_cost(g)
