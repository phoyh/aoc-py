from typing import Callable
import re
import itertools as it

from api import file

REGEX_TO_OP = {
	r'(\d)': lambda n, d: int(f'{n}{d}'),
	r'\*(\d)': lambda n, d: n * int(d),
	r'/(\d)': lambda n, d: n // int(d),
	r'(\d)->(\d)': lambda n, d1, d2: int(str(n).replace(d1, d2)),
	r'oct': lambda n: int(f'{n:o}'),
	r'bksp': lambda n: n // 10
}

def button_str_to_func(s: str, limit = 10000) -> Callable[[int], int]:
	assert s[0] == '[' and s[-1] == ']', s
	for r, op in REGEX_TO_OP.items():
		if (m := re.fullmatch(r, s[1:-1])):
			return lambda n: res if (res := op(n, *m.groups())) < limit else n
	assert False, s

def get_buttons() -> list[Callable[[int], int]]:
	return [
		button_str_to_func(bs)
		for bs in file.readall('2026/05').split()
	]

def test_first():
	result_nums = {
		b1(b2(b3(0)))
		for b1, b2, b3 in it.product(get_buttons(), repeat=3)
	}
	assert 23672 == sum(result_nums)

def test_second():
	buttons = get_buttons()
	todo = [0]
	result_nums = set()
	while todo:
		n = todo.pop()
		if n not in result_nums:
			result_nums.add(n)
			todo.extend(b(n) for b in buttons)
	assert 40676585 == sum(result_nums)
