import math

from api import file

def get_source_idx(target_idx: int, seed: str) -> int:
	assert target_idx >= len(seed)
	i = target_idx - len(seed)
	# nth generation block: n(n-1)/2 < i+1 <= n(n+1)/2 (note: i is 0-indexed, n not)
	n = math.ceil(-.5 + math.sqrt(.25 + 2 * (i + 1)))
	block_offset = n - 1
	pos_in_block = n * (n + 1) // 2 - (i + 1)
	return block_offset + pos_in_block

def get_char(idx: int, seed: str) -> str:
	if idx < len(seed):
		return seed[idx]
	return get_char(get_source_idx(idx, seed), seed)

def get_pwd_spec() -> tuple[str, int, int]:
	seed, start_1_based, length = file.lines('2026/08', lambda l: l.split()[-1])
	assert len(seed) > 1, 'violated constraint for triangular reduction'
	return seed, int(start_1_based) - 1, int(length)

def get_pwd(seed, pwd_start, pwd_len):
	return ''.join(
		get_char(i, seed)
		for i in range(pwd_start, pwd_start + pwd_len)
	)

def test_index_redux():
	seed = 'abc'
	assert 0 == get_source_idx(3, seed)
	assert 2 == get_source_idx(4, seed)
	assert 1 == get_source_idx(5, seed)
	assert 4 == get_source_idx(6, seed)
	assert 3 == get_source_idx(7, seed)
	assert 2 == get_source_idx(8, seed)
	assert 6 == get_source_idx(9, seed)

def test_first():
	assert 'gsqcjhtqgsjhtnct' == get_pwd(*get_pwd_spec())

def test_second():
	seed, pwd_start, pwd_len = get_pwd_spec()
	pwd_start += 100000000000000
	assert 'jcqtnsjhtncgsjhq' == get_pwd(seed, pwd_start, pwd_len)
