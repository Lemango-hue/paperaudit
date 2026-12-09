# Recomputation written by paperaudit; runs with the Python standard library only.
import math


def phi(z):
    return 0.5 * math.erfc(-z / math.sqrt(2))


m1, s1, n1 = 17.7, 2.7, 255
m2, s2, n2 = 17.1, 2.6, 2122   # n taken from the paper: 255 cases of 2377 participants
v1, v2 = s1**2 / n1, s2**2 / n2
t = (m1 - m2) / math.sqrt(v1 + v2)
df = (v1 + v2)**2 / (v1**2 / (n1 - 1) + v2**2 / (n2 - 1))   # Welch
try:
    from scipy.stats import t as tdist
    p, how = 2 * tdist.sf(abs(t), df), f'Welch t, df = {df:.0f}'
except ImportError:  # standard library only: the normal approximation, a little smaller
    p, how = 2 * (1 - phi(abs(t))), 'normal approximation (scipy not installed)'
print('two-sample t =', round(t, 2), ' two-sided P =', f'{p:.2g}', f'({how})')
print('P reported in the paper: < 0.001')
