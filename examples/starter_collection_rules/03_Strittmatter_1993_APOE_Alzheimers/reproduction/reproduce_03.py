# Recomputation written by paperaudit; runs with the Python standard library only.
import math


def phi(z):
    return 0.5 * math.erfc(-z / math.sqrt(2))


# data/table_1_allele_frequencies.csv, row 2 (E2): frequency x denominator -> counts (each column's
# counts are shared out so that they add up to its denominator, every one within the rounding of
# its written frequency)
k1, n1 = 7, 166   # familial_alzheimers: 0.04 x 166 = 6.64
k2, n2 = 19, 182   # study_controls: 0.1 x 182 = 18.20
a, b, c, d = k1, n1 - k1, k2, n2 - k2
N = a + b + c + d
chi2 = N * (a*d - b*c)**2 / ((a+b)*(c+d)*(a+c)*(b+d))
print(f'{k1}/{n1} vs {k2}/{n2}: chi-square(1) =', round(chi2, 2), ' P =', 2*(1-phi(math.sqrt(chi2))))
print('odds ratio:', round(a*d/(b*c), 2))
