from collections import Counter
import math
from api import file

def get_nums():
	return file.lines('2026/01', int)

def test_first():
	nums = get_nums()
	top3 = [k for k, _ in Counter(nums).most_common(3)]
	assert 236505828 == math.prod(top3)

def test_second():
	nums = get_nums()
	top3 = [k for k, _ in Counter(nums).most_common()[-3:]]
	assert 275757876 == math.prod(top3)
