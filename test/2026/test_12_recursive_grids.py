from collections import defaultdict

from api import file, graph, P, PDict
N, S, W, E  = NSWE = P.NSWE()

Connections = defaultdict[P, dict[P, int]] # consumers can directly read without checking keys

def get_input() -> tuple[dict[str, PDict], dict[str, PDict]]:
	g_mundane_by_room = {}
	g_recursive_by_room = {}
	for seg in file.readall('2026/12_ex').split('\n\n\n'):
		header, recursive_sec, mundane_sec = seg.split('\n\n')
		room = header.split('"')[1]
		g_recursive_by_room[room] = PDict.from_lines(recursive_sec.split('\n'))
		g_mundane_by_room[room] = PDict.from_lines(mundane_sec.split('\n'))
	return g_recursive_by_room, g_mundane_by_room

def get_expected_directional_openings(g: PDict) -> set[tuple[P, P]]:
	g_side, _ = g.size_by_dim()
	return {
		(N, P((g_side // 2, 0))),
		(S, P((g_side // 2, g_side - 1))),
		(W, P((0, g_side // 2))),
		(E, P((g_side - 1, g_side // 2))),
	}

def get_mundane_connections(g: PDict) -> Connections:
	expected_directional_openings = get_expected_directional_openings(g)
	dots = g.by_value('.')
	fringe_openings = g.fringe().by_value('.')
	assert len(fringe_openings) == 4 and all(
		p in fringe_openings
		for _, p in expected_directional_openings
	)
	result = defaultdict(dict)
	for dir1, p1 in expected_directional_openings:
		cost_path_by_end = graph.dijkstra_to_all(
			start=p1,
			neighbors=lambda p: p.neighbors(within=dots)
		)
		for dir2, p2 in expected_directional_openings - {(dir1, p1)}:
			if p2 in cost_path_by_end:
				cost, _ = cost_path_by_end[p2]
				result[dir1][dir2] = cost
	return result

def get_neighbors_for_recursive(move: tuple[P, P], g_rec: PDict,
        con_by_room: dict[str, Connections]) -> dict[tuple[P, P], int]:
	dr, p = move
	if p not in g_rec:
		return {}
	room = g_rec[p]
	connections = con_by_room[room][-dr] # came through opening (move opposite to its bearing)
	return {
		(ndr, ndr + p): cost
		for ndr, cost in connections.items()
	}

def get_recursive_connections(g_rec: PDict, con_by_room: dict[str, Connections]) \
		-> Connections:
	expected_directional_openings = get_expected_directional_openings(g_rec)
	potential_openings = {
		(dr, p)
		for p in g_rec.fringe()
		for dr in NSWE
		if p + dr not in g_rec
	}
	result = defaultdict(dict)
	for op1 in potential_openings:
		dir1, p1 = op1
		cost_path_by_end = graph.dijkstra_to_all(
			start=(-dir1, p1), # move from outside into opening
			neighbors=lambda move: get_neighbors_for_recursive(move, g_rec, con_by_room)
		)
		for op2 in potential_openings - {op1}:
			dir2, p2 = op2
			end = dir2, p2 + dir2 # needs to move out
			if end in cost_path_by_end:
				cost, path = cost_path_by_end[end]
				# result-saving drops detailed opening position (only direction used)
				# ensure that the input only yields centered results
				assert (dir1, p1) in expected_directional_openings
				assert (dir2, p2) in expected_directional_openings
				real_cost = len(path) - 2 + cost # need to step from room to room
				result[dir1][dir2] = real_cost
	return result

def test_mundane():
	_, g_mundane_by_room = get_input()
	t_con = get_mundane_connections(g_mundane_by_room['T'])
	assert 3 == len(t_con[N])
	assert t_con[W][E] == 6
	assert 0 == len(get_mundane_connections(g_mundane_by_room['9']))

def test_recursive():
	g_recursive_by_room, g_mundane_by_room = get_input()
	mundane_con_by_room = {room: get_mundane_connections(g) for room, g in g_mundane_by_room.items()}
	rec_con = get_recursive_connections(g_recursive_by_room['T'], mundane_con_by_room)
	assert 40 == rec_con[W][E]

def test_full():
	g_recursive_by_room, g_mundane_by_room = get_input()
	con_by_room = {room: get_mundane_connections(g) for room, g in g_mundane_by_room.items()}
	for _ in range(9): # 1 recursive on mundane + 8 recursive expansions
		con_by_room = {
			room: get_recursive_connections(g, con_by_room)
			for room, g in g_recursive_by_room.items()
		}
	assert 19472200 == con_by_room['T'][W][E]
