from collections import deque
from api import file

def match_once_and_cyclic(candidate: str, code: str):
	result_once = False
	for i, c in enumerate(code):
		if i == len(candidate):
			result_once = True
		if c not in ('?', candidate[i % len(candidate)]):
			return result_once, False
	return result_once, True

def shortest_prefix(code: str) -> str:
	colors = 'roygbv'
	todo = deque(list(colors))
	while True:
		candidate = deque.popleft(todo)
		matches_once, matches_cyclic = match_once_and_cyclic(candidate, code)
		if matches_cyclic:
			return candidate
		if matches_once:
			for cl in colors:
				deque.append(todo, candidate + cl)

def shortest_prefix_len_by_fixture_sets(code: str) -> int:
	prefix_len = 1
	while prefix_len < len(code):
		fixtures_by_group = [
			{
				code[i]
				for i in range(i_start, len(code), prefix_len)
				if code[i] != '?'
			}
			for i_start in range(0, prefix_len)
		]
		if all(len(f) <= 1 for f in fixtures_by_group):
			return prefix_len
		prefix_len += 1
	return prefix_len

def test_first():
	codes = file.lines('2026/04_ex')
	result = sum(len(shortest_prefix(c)) for c in codes)
	assert 16 == result

def test_second():
	codes = file.lines('2026/04_ex')
	result = shortest_prefix_len_by_fixture_sets(''.join(codes))
	assert 29 == result
