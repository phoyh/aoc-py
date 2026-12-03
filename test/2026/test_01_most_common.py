from collections import Counter
import math
from api import file

def test_first():
	nums = file.lines('2026/01_ex', int)
	top3 = [k for k, _ in Counter(nums).most_common(3)]
	assert 186276 == math.prod(top3)
