import itertools as it
from collections import Counter

from api import file

COLORS = 'roygbv'

def get_program():
	return file.readall('2026/02')

def jump_cost_from_to(f: int, t: int):
	return (t - f - 1) % len(COLORS) + 1

def test_first():
	seq = [COLORS.index(c) for c in get_program()]
	result = sum(
		jump_cost_from_to(a, b)
		for a, b in it.pairwise([0] + seq)
	)
	assert 3225 == result

def test_second():
	cnt_by_color = Counter(get_program())
	pos = 0
	result = 0
	# choose color order such that color switch costs maximized
	for c in COLORS[0] + COLORS[:0:-1]:
		ci = COLORS.index(c)
		cnt = cnt_by_color[c]
		if cnt > 0:
			result += jump_cost_from_to(pos, ci) + (cnt - 1) * len(COLORS)
			pos = ci
	assert 5455 == result
		