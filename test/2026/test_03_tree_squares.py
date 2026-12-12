import itertools as it

from api import file, P, PDict
N, S, W, E = P.NSWE()

def get_grid():
	return PDict.from_lines(file.lines('2026/03_ex'))

def get_square_count_for_pair(trees: set[P], t1: P, t2: P) -> int:
	dx, dy = t2 - t1
	is_clockwise = t2 + (-dy, dx) in trees and t1 + (-dy, dx) in trees
	is_anticlockwise = t2 + (dy, -dx) in trees and t1 + (dy, -dx) in trees
	return is_clockwise + is_anticlockwise

def test_first():
	g = get_grid()
	trees = g.by_value('#')
	result = sum(
		all(t + (dt * s) in trees for dt in [E, S, S + E])
	    for t in trees
		for s in range(1, min(g.size_by_dim() - t))
    )
	assert 1 == result

def test_second():
	trees = get_grid().by_value('#')
	drawn_squares = sum(
		get_square_count_for_pair(trees, t1, t2)
		for t1, t2 in it.combinations(trees, 2)
	)
	result = drawn_squares // 4 # 4 pairs per rectangle -> remove double-counting
	assert 5 == result
