import z3

from api import file, z3result

def zcs(name: str) -> tuple[z3.ArithRef, z3.ArithRef]:
	zx, zy = z3.Reals(f'x{name} y{name}')
	return zx, zy

def get_coordinates(target_name: str) -> tuple[int, int]:
	s = z3.Solver()
	for l in file.lines('2026/07'):
		name, _, prep_or_coord, *words = l.split()
		match prep_or_coord:
			case 'at':
				cs = map(int, words[0].split(','))
				s.add(*[ne == c for ne, c in zip(zcs(name), cs)])
			case 'between':
				a, _, b = words
				s.add(*[
					ne * 2 == ae + be
					for ne, ae, be in zip(zcs(name), zcs(a), zcs(b))
				])
			case _:
				a = words[1]
				diff_cs = map(int, prep_or_coord.split(','))
				s.add(*[
					ne == ae + c
					for ne, ae, c in zip(zcs(name), zcs(a), diff_cs)
				])
	# targets always have int coordinates
	result = z3result.next_int_tuple(s, zcs(target_name))
	assert s.check() == z3.unsat
	assert result and len(result) == 2
	return result

def test_first():
	assert (10044,11358) == get_coordinates('SHOVEL')

def test_second():
	assert (10292,14807) == get_coordinates('X')
