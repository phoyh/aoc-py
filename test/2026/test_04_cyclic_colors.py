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

def test_first():
	codes = file.lines('2026/04_ex')
	result = sum(len(shortest_prefix(c)) for c in codes)
	assert 16 == result
