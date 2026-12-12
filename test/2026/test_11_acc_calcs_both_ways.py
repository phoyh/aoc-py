from typing import Callable

from api import file, Cube, CubeSet

def forward_fns(l: str) -> Callable[[int], int]:
	_, _, a, op, b, *ifs = l.split()
	fn = lambda acc: acc + int(b) if op == '+' else int(a) - acc
	if ifs:
		_, _, cond, c = ifs
		return lambda acc: fn(acc) if (
			cond == '<' and acc < int(c) or cond == '>' and acc > int(c)
		) else acc
	return fn

def split_and_take(cond: str, limit: int, cs: CubeSet, take_fulfilled_side: bool) -> CubeSet:
	match cond:
		case '>':
			return cs.split(0, limit)[take_fulfilled_side]
		case '<':
			return cs.split(0, limit - 1)[1 - take_fulfilled_side]
		case _:
			assert False

def exec_backwards(l: str, cs: CubeSet) -> CubeSet:
	_, _, a, op_to_reverse, b, *ifs = l.split()
	fn = lambda acc: acc - int(b) if op_to_reverse == '+' else int(a) - acc
	fn_ivs = lambda ivs: [
		(min(fn(x) for x in iv), max(fn(x) for x in iv))
		for iv in ivs
	]
	if not ifs:
		return cs.apply_fn(fn_ivs)
	_, _, cond, limit = ifs
	cs_no_pass = split_and_take(cond, int(limit), cs, False)
	cs_prior_if_pass = split_and_take(cond, int(limit), cs.apply_fn(fn_ivs), True)
	return cs_no_pass | cs_prior_if_pass

def test_first():
	fns = file.lines('2026/11', forward_fns)
	acc = 2026
	for fn in fns:
		acc = fn(acc)
	assert 98474715 == acc

def test_second():
	accs = CubeSet([Cube([(2026, 2026)])], auto_normalize = False)
	for l in file.lines('2026/11_ex')[::-1]:
		accs = exec_backwards(l, accs)
		accs.normalize() # normalize exactly once per step
	assert 40 == len(accs)
