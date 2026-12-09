# Recomputation written by paperaudit; runs with the Python standard library only.
import math


def phi(z):
    return 0.5 * math.erfc(-z / math.sqrt(2))


p1, se1 = 0.5, 0.06
p2, se2 = 0.16, 0.03
z = (p1 - p2) / math.sqrt(se1**2 + se2**2)
print('Z implied by the two estimates:', round(z, 2), ' two-sided P:', 2 * (1 - phi(abs(z))))
print('Z reported in the paper: 2.44')
