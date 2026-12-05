import time

import igraph as ig
import numpy as np
from joblib import Parallel, delayed
from scipy.optimize import curve_fit


class UnionFind:
    def __init__(self, size):
        self.parent = np.arange(size)
        self.size = np.ones(size, dtype=int)
        self.max_size = 0

    def find(self, i):
        root = i
        while self.parent[root] != root:
            root = self.parent[root]

        current = i
        while current != root:
            nxt = self.parent[current]
            self.parent[current] = root
            current = nxt
        return root

    def union(self, i, j):
        root_i = self.find(i)
        root_j = self.find(j)

        if root_i != root_j:
            if self.size[root_i] < self.size[root_j]:
                root_i, root_j = root_j, root_i

            self.parent[root_j] = root_i
            self.size[root_i] += self.size[root_j]
            if self.size[root_i] > self.max_size:
                self.max_size = self.size[root_i]


def simulate_single_run_uf(n, k, f_sim):
    p_prob = k / (n - 1)
    graph = ig.Graph.Erdos_Renyi(n=n, p=p_prob, directed=False)
    adj_list = graph.get_adjlist()

    shuffled_nodes = np.arange(n)
    np.random.shuffle(shuffled_nodes)
    uf = UnionFind(n)
    is_active = np.zeros(n, dtype=bool)
    max_size_history = np.zeros(n + 1, dtype=int)

    n_active = 0
    for node in shuffled_nodes:
        is_active[node] = True
        n_active += 1
        if uf.max_size == 0:
            uf.max_size = 1
        for neighbor in adj_list[node]:
            if is_active[neighbor]:
                uf.union(node, neighbor)
        max_size_history[n_active] = uf.max_size

    run_results = np.zeros(len(f_sim))
    for j, f in enumerate(f_sim):
        n_keep = int(n * (1 - f))
        run_results[j] = max_size_history[n_keep] / n
    return run_results


def build_adaptive_f_grid(
    fc,
    f_min=0.0,
    f_max=0.99,
    dense_half_width=0.12,
    n_left=10,
    n_center=30,
    n_right=10,
):
    left_edge = max(f_min, fc - dense_half_width)
    right_edge = min(f_max, fc + dense_half_width)
    parts = []

    if left_edge > f_min:
        parts.append(np.linspace(f_min, left_edge, n_left, endpoint=False))
    else:
        parts.append(np.array([f_min]))

    parts.append(np.linspace(left_edge, right_edge, n_center, endpoint=False))

    if right_edge < f_max:
        parts.append(np.linspace(right_edge, f_max, n_right))
    else:
        parts.append(np.array([f_max]))

    f_grid = np.unique(np.concatenate(parts))
    return f_grid[(f_grid >= f_min) & (f_grid <= f_max)]


def linear_scaling(x, amplitude, intercept):
    return amplitude * (intercept - x)


def theoretical_fc(k, coefficient):
    return 1 - (coefficient / k)


def run_simulation(n=10000, m=5):
    k_list = np.arange(2, 12)
    dense_half_width = 0.12
    n_f_left = 10
    n_f_center = 30
    n_f_right = 10

    s_norm_all = {}
    s_std_all = {}
    f_sim_all = {}
    fc_measured = []
    fc_err = []

    print(f"Starting parallel Union-Find simulation (N={n}, M={m})...")
    start_total = time.time()

    for k in k_list:
        step_start = time.time()
        expected_fc = 1 - (1 / k)
        f_sim = build_adaptive_f_grid(
            expected_fc,
            dense_half_width=dense_half_width,
            n_left=n_f_left,
            n_center=n_f_center,
            n_right=n_f_right,
        )
        results = Parallel(n_jobs=-1)(
            delayed(simulate_single_run_uf)(n, k, f_sim) for _ in range(m)
        )
        s_results = np.array(results)
        s_norm_runs = np.divide(
            s_results,
            s_results[:, [0]],
            out=np.zeros_like(s_results),
            where=s_results[:, [0]] != 0,
        )
        s_norm = np.mean(s_norm_runs, axis=0)
        s_std = (
            np.std(s_norm_runs, axis=0, ddof=1)
            if m > 1
            else np.zeros_like(s_norm)
        )
        s_norm_all[k] = s_norm
        s_std_all[k] = s_std
        f_sim_all[k] = f_sim

        mask = (
            (f_sim >= expected_fc - 0.15)
            & (f_sim <= expected_fc - 0.03)
            & (s_norm < 0.8)
        )
        try:
            popt, pcov = curve_fit(
                linear_scaling,
                f_sim[mask],
                s_norm[mask],
                p0=[2.0, expected_fc],
            )
            measured_fc = popt[1]
            error = np.sqrt(pcov[1, 1])
        except Exception:
            measured_fc = np.nan
            error = np.nan

        fc_measured.append(measured_fc)
        fc_err.append(error)
        print(
            f"k={k:2d} | N_f={len(f_sim):2d} "
            f"| theoretical fc={expected_fc:.3f} "
            f"| measured fc={measured_fc:.3f} "
            f"| Time: {time.time() - step_start:.1f} s"
        )

    fc_measured = np.array(fc_measured)
    fc_err = np.array(fc_err)
    print(f"\nCompleted in {time.time() - start_total:.2f} seconds!")
    return k_list, f_sim_all, s_norm_all, s_std_all, fc_measured, fc_err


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
