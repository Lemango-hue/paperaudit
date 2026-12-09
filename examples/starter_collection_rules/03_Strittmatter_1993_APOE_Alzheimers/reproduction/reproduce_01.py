# Recomputation written by paperaudit; runs with the Python standard library only.
import math


def phi(z):
    return 0.5 * math.erfc(-z / math.sqrt(2))


z = 2.44
print('two-sided P from z:', 2 * (1 - phi(abs(z))))
