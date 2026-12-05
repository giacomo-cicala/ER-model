import time
import random

import igraph as ig
import numpy as np
from joblib import Parallel, delayed
from scipy.optimize import curve_fit

from .theory import theoretical_s_chi


def simulate_single_graph(n, p, seed=None):
    if seed is not None:
        ig.set_random_number_generator(random.Random(seed))
    graph = ig.Graph.Erdos_Renyi(n=n, p=p, directed=False)
    sizes = graph.connected_components().sizes()
    sizes.sort(reverse=True)

    if not sizes:
        return 0.0, 0.0

    s_value = sizes[0] / n
    finite_clusters = sizes[1:]
    if finite_clusters:
        sum_sq = sum(size ** 2 for size in finite_clusters)
        sum_lin = sum(finite_clusters)
        chi_value = sum_sq / sum_lin
    else:
        chi_value = 0.0

    return s_value, chi_value


def run_simulation(n=100000, m=20):
    k_sim = np.concatenate([
        np.linspace(0, 0.75, 10),
        np.linspace(0.76, 1.25, 35),
        np.linspace(1.3, 1.75, 6),
        np.linspace(1.9, 5.0, 14),
    ])
    k_sim.sort()

    s_mean, s_err, chi_mean, chi_err = [], [], [], []

    print(f"Starting IGRAPH simulation (N={n}, M={m})...")
    start_time = time.time()

    for k in k_sim:
        p = k / (n - 1)
        results = Parallel(n_jobs=-1)(
            delayed(simulate_single_graph)(
                n,
                p,
                seed=10000 * int(k * 100) + index,
            )
            for index in range(m)
        )
        s_ensemble = [result[0] for result in results]
        chi_ensemble = [result[1] for result in results]

        s_mean.append(np.mean(s_ensemble))
        s_err.append(np.std(s_ensemble, ddof=1) / np.sqrt(m))
        chi_mean.append(np.mean(chi_ensemble))
        chi_err.append(np.std(chi_ensemble, ddof=1) / np.sqrt(m))

    k_sim, s_mean, s_err, chi_mean, chi_err = map(
        np.array, [k_sim, s_mean, s_err, chi_mean, chi_err]
    )
    print(f"Completed in {time.time() - start_time:.2f} seconds!")
    return k_sim, s_mean, s_err, chi_mean, chi_err


def fit_s(k, amplitude, beta):
    return amplitude * (k - 1.0) ** beta


def fit_chi_symmetric(k, amplitude, gamma):
    return amplitude * np.abs(1.0 - k) ** (-gamma)


def fit_results(k_sim, s_mean, s_err, chi_mean, chi_err):
    mask_s = (k_sim > 1.0) & (k_sim < 1.1)
    popt_s, pcov_s = curve_fit(
        fit_s, k_sim[mask_s], s_mean[mask_s],
        sigma=s_err[mask_s], absolute_sigma=True, p0=[2.0, 1.0]
    )
    err_fit_s = np.sqrt(np.diag(pcov_s))

    mask_chi = ((k_sim > 0) & (k_sim < 0.95)) | ((k_sim > 1.05) & (k_sim < 2))
    popt_chi, pcov_chi = curve_fit(
        fit_chi_symmetric, k_sim[mask_chi], chi_mean[mask_chi],
        sigma=chi_err[mask_chi], absolute_sigma=True, p0=[1.0, 1.0]
    )
    err_fit_chi = np.sqrt(np.diag(pcov_chi))

    residual_s = (s_mean[mask_s] - fit_s(k_sim[mask_s], *popt_s)) / s_err[mask_s]
    chi2_s = np.sum(residual_s ** 2)
    ndof_s = np.count_nonzero(mask_s) - len(popt_s)
    chi2_red_s = chi2_s / ndof_s if ndof_s > 0 else np.nan

    residual_chi = (
        chi_mean[mask_chi] - fit_chi_symmetric(k_sim[mask_chi], *popt_chi)
    ) / chi_err[mask_chi]
    chi2_chi = np.sum(residual_chi ** 2)
    ndof_chi = np.count_nonzero(mask_chi) - len(popt_chi)
    chi2_red_chi = chi2_chi / ndof_chi if ndof_chi > 0 else np.nan

    return (
        popt_s, err_fit_s, chi2_red_s,
        popt_chi, err_fit_chi, chi2_red_chi,
    )
