import itertools as it
from api import file

def test_first():
	colors = 'roygbv'
	seq = [colors.index(c) for c in file.readall('2026/02_ex')]
	result = sum(
		(b - a - 1) % len(colors) + 1
		for a, b in it.pairwise([0] + seq)
	)
	assert 30 == result
