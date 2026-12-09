# Recomputation written by paperaudit; runs with the Python standard library only.
import math


def phi(z):
    return 0.5 * math.erfc(-z / math.sqrt(2))


# data/figure_1b_diabetes_incidence_counts.csv: 'incident_diabetes_cases' out of 'participants_at_risk', one row per group (in file order)
cases = [41, 169, 45]
at_risk = [605, 1562, 267]
for k, n in zip(cases, at_risk):
    print(f'{k}/{n} = {100*k/n:.1f}%')
N, K = sum(at_risk), sum(cases)
p = K / N
chi2 = sum((k - n*p)**2 / (n*p) + ((n-k) - n*(1-p))**2 / (n*(1-p)) for k, n in zip(cases, at_risk))
print('chi-square:', round(chi2, 2), 'df', len(cases) - 1)
w = range(len(cases))
T = sum(wi*(k - n*p) for wi, k, n in zip(w, cases, at_risk))
V = p*(1-p)*(sum(n*wi*wi for wi, n in zip(w, at_risk)) - sum(n*wi for wi, n in zip(w, at_risk))**2 / N)
z = T / math.sqrt(V)
print('Cochran-Armitage trend z =', round(z, 2), ' P =', 2*(1-phi(abs(z))))
