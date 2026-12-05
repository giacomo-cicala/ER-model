import numpy as np
from scipy.optimize import fsolve


def theoretical_s_chi(k_mean):
    """Calculate S and susceptibility chi for a mean degree."""
    if np.isclose(k_mean, 1.0):
        return 0.0, np.inf
    if k_mean < 1.0:
        return 0.0, 1.0 / (1.0 - k_mean)

    func = lambda x: x - 1 + np.exp(-k_mean * x)
    s = fsolve(func, x0=0.5)[0]
    chi = 1.0 / (1.0 - k_mean + k_mean * s)
    return s, chi
