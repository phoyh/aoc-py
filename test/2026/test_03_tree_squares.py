from api import file, P, PDict
N, S, W, E = P.NSWE()

def test_first():
	g = PDict.from_lines(file.lines('2026/03_ex'))
	trees = g.by_value('#')
	result = sum(
		all(t + (dt * s) in trees for dt in [E, S, S + E])
	    for t in trees
		for s in range(1, min(g.size_by_dim() - t))
    )
	assert 5 == result
