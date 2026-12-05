import igraph as ig
import numpy as np
import random
from joblib import Parallel, delayed
from scipy.optimize import curve_fit


def linear_scaling(x, amplitude, intercept):
    return amplitude * (intercept - x)


def theoretical_fc(k, coefficient):
    return 1 - (coefficient / k)


def simulate_run(k, n, f_sim, seed):
    ig.set_random_number_generator(random.Random(int(seed)))
    rng = np.random.default_rng(seed)
    p_prob = k / (n - 1)
    graph = ig.Graph.Erdos_Renyi(n=n, p=p_prob, directed=False)
    shuffled_nodes = rng.permutation(n)
    s_run = np.zeros(len(f_sim))

    for j, f in enumerate(f_sim):
        n_keep = int(n * (1 - f))
        if n_keep > 0:
            subgraph = graph.subgraph(shuffled_nodes[:n_keep])
            sizes = subgraph.connected_components().sizes()
            s_run[j] = max(sizes) / n if sizes else 0.0
        else:
            s_run[j] = 0.0

    return s_run


def run_simulation(n=100000, m=20, k_list=None, f_sim=None, n_jobs=-1):
    k_list = np.arange(2, 12) if k_list is None else k_list
    f_sim = np.linspace(0.0, 0.99, 100) if f_sim is None else f_sim
    s_norm_all = {}
    s_std_all = {}
    fc_measured = []
    fc_err = []

    print(
        f"Starting parallel simulation for k from {k_list[0]} "
        f"to {k_list[-1]} (N={n}, M={m}, n_jobs={n_jobs})..."
    )

    for k in k_list:
        seeds = [1000 * k + i for i in range(m)]
        s_runs = Parallel(n_jobs=n_jobs, prefer="processes")(
            delayed(simulate_run)(k, n, f_sim, seed) for seed in seeds
        )
        s_results = np.array(s_runs)
        s_norm_runs = np.divide(
            s_results,
            s_results[:, [0]],
            out=np.zeros_like(s_results),
            where=s_results[:, [0]] != 0,
        )
        s_norm = np.mean(s_norm_runs, axis=0)
        s_std = np.std(s_norm_runs, axis=0, ddof=1) if m > 1 else np.zeros_like(s_norm)
        s_norm_all[k] = s_norm
        s_std_all[k] = s_std

        expected_fc = 1 - (1 / k)
        mask = (
            (f_sim >= expected_fc - 0.15)
            & (f_sim <= expected_fc - 0.03)
            & (s_norm < 0.8)
        )
        try:
            popt, pcov = curve_fit(
                linear_scaling, f_sim[mask], s_norm[mask],
                p0=[2.0, expected_fc]
            )
            fc_measured.append(popt[1])
            fc_err.append(np.sqrt(pcov[1, 1]))
        except Exception:
            fc_measured.append(np.nan)
            fc_err.append(np.nan)

        print(
            f"k = {k:2d} | theoretical fc: {expected_fc:.3f} "
            f"| measured fc: {fc_measured[-1]:.3f}"
        )

    return (
        k_list,
        f_sim,
        s_norm_all,
        s_std_all,
        np.array(fc_measured),
        np.array(fc_err),
    )


def fit_fc(k_list, fc_measured, fc_err):
    valid_mask = (
        np.isfinite(fc_measured)
        & np.isfinite(fc_err)
        & (fc_err > 0)
    )
    k_valid = k_list[valid_mask]
    fc_valid = fc_measured[valid_mask]
    err_valid = fc_err[valid_mask]

    if len(k_valid) < 2:
        return np.nan, np.nan, np.nan

    popt, pcov = curve_fit(
        theoretical_fc,
        k_valid,
        fc_valid,
        sigma=err_valid,
        absolute_sigma=True,
    )
    coefficient = popt[0]
    coefficient_err = np.sqrt(pcov[0, 0])
    residuals = fc_valid - theoretical_fc(k_valid, coefficient)
    chi2 = np.sum((residuals / err_valid) ** 2)
    dof = len(k_valid) - 1
    chi2_reduced = chi2 / dof if dof > 0 else np.nan
    return coefficient, coefficient_err, chi2_reduced
