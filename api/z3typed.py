from typing import cast

import z3

###########
# wrapper class for typed versions of z3 methods
###########

class Tz3:

	@staticmethod
	def abs(x: z3.ExprRef) -> z3.ArithRef:
		return cast(z3.ArithRef, z3.Abs(x))
