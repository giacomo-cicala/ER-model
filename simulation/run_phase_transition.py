import matplotlib.pyplot as plt
import numpy as np

from source.io_utils import save_figure
from source.phase_transition import (
    fit_chi_symmetric,
    fit_results,
    fit_s,
    run_simulation,
)
from source.theory import theoretical_s_chi


TITLE_FS = 20
AXIS_FS = 20
TICK_FS = 14
LEGEND_FS = 16


def main():
    k_sim, s_mean, s_err, chi_mean, chi_err = run_simulation(n=100000, m=20)
    popt_s, err_s, chi2_s, popt_chi, err_chi, chi2_chi = fit_results(
        k_sim, s_mean, s_err, chi_mean, chi_err
    )

    k_theory = np.linspace(0, 5, 1000)
    s_theory, chi_theory = zip(
        *(theoretical_s_chi(k) for k in k_theory)
    )

    print("=== S fit results ===")
    print(f"A         = {popt_s[0]:.6f} +/- {err_s[0]:.6f}")
    print(f"beta      = {popt_s[1]:.6f} +/- {err_s[1]:.6f}")
    print(f"reduced chi2 = {chi2_s:.6f}")
    print("\n=== chi fit results ===")
    print(f"B         = {popt_chi[0]:.10f} +/- {err_chi[0]:.10f}")
    print(f"gamma     = {popt_chi[1]:.10f} +/- {err_chi[1]:.10f}")
    print(f"reduced chi2 = {chi2_chi:.6f}")

    x_max = max(np.max(k_sim), np.max(k_theory))

    fig, ax = plt.subplots(figsize=(10, 7))
    ax.plot(k_theory, s_theory, "k-", alpha=0.3, lw=4, label="Theory ($N \\to \\infty$)")
    ax.errorbar(k_sim, s_mean, yerr=s_err, fmt="o", c="navy", markersize=6, capsize=3,
                label=f"Data ($N={100000}, M={20}$)")
    ax.axvline(x=1.0, color="gray", linestyle=":", alpha=0.8)
    ax.set_xlim(0, x_max)
    ax.set_ylim(0, 1.05)
    ax.set_xlabel(r"$\langle k \rangle$", fontsize=AXIS_FS)
    ax.set_ylabel("$S$", fontsize=AXIS_FS)
    ax.set_title("Order Parameter $S$", fontsize=TITLE_FS)
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend(fontsize=LEGEND_FS, loc="center right")
    ax.tick_params(axis="x", which="both", labelsize=TICK_FS)
    ax.tick_params(axis="y", which="both", labelsize=TICK_FS)
    plt.tight_layout()
    save_figure(fig, "S.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 7))
    ax.plot(k_theory, s_theory, "k-", alpha=0.3, lw=4, label="Theory ($N \\to \\infty$)")
    ax.errorbar(k_sim, s_mean, yerr=s_err, fmt="o", c="navy", markersize=6, capsize=3,
                label="Data ($N=100000, M=20$)")
    k_fit = np.linspace(1.00, 1.2, 200)
    ax.plot(k_fit, fit_s(k_fit, *popt_s), "r--", lw=2.5,
            label=f"Fit: $\\beta = {popt_s[1]:.2f} +/- {err_s[1]:.2f}$")
    ax.axvline(x=1.0, color="gray", linestyle=":", alpha=0.8)
    ax.set_xlim(1.0, 1.2)
    ax.set_ylim(0, 0.5)
    ax.set_xlabel(r"$\langle k \rangle$", fontsize=AXIS_FS)
    ax.set_ylabel("$S$", fontsize=AXIS_FS)
    ax.set_title("Order Parameter $S$ with fit", fontsize=TITLE_FS)
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend(fontsize=LEGEND_FS)
    ax.tick_params(axis="x", which="both", labelsize=TICK_FS)
    ax.tick_params(axis="y", which="both", labelsize=TICK_FS)
    plt.tight_layout()
    save_figure(fig, "S_fit.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 7))
    ax.plot(k_theory, chi_theory, "k-", alpha=0.3, lw=4, label="Theory ($N \\to \\infty$)")
    ax.errorbar(k_sim, chi_mean, yerr=chi_err, fmt="o", c="darkorange", markersize=6,
                capsize=3, label="Data ($N=100000, M=20$)")
    ax.axvline(x=1.0, color="gray", linestyle=":", alpha=0.8)
    ax.set_xlim(0, x_max)
    ax.set_ylim(0, max(chi_mean) * 1.2)
    ax.set_xlabel(r"$\langle k \rangle$", fontsize=AXIS_FS)
    ax.set_ylabel(r"$\chi$", fontsize=AXIS_FS)
    ax.set_title("Susceptibility $\\chi$", fontsize=TITLE_FS)
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend(fontsize=LEGEND_FS)
    ax.tick_params(axis="x", which="both", labelsize=TICK_FS)
    ax.tick_params(axis="y", which="both", labelsize=TICK_FS)
    plt.tight_layout()
    save_figure(fig, "chi.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 7))
    ax.plot(k_theory, chi_theory, "k-", alpha=0.3, lw=4, label="Theory ($N \\to \\infty$)")
    ax.errorbar(k_sim, chi_mean, yerr=chi_err, fmt="o", c="darkorange", markersize=6,
                capsize=3, label="Data ($N=100000, M=20$)")
    k_sub = np.linspace(0.0, 0.99, 100)
    k_sup = np.linspace(1.01, 2.0, 120)
    ax.plot(k_sub, fit_chi_symmetric(k_sub, *popt_chi), "r--", lw=2.5,
            label=f"Fit: $\\gamma = {popt_chi[1]:.3f} +/- {err_chi[1]:.3f}$")
    ax.plot(k_sup, fit_chi_symmetric(k_sup, *popt_chi), "r--", lw=2.5)
    ax.axvline(x=1.0, color="gray", linestyle=":", alpha=0.8)
    ax.set_xlim(0, 2)
    ax.set_ylim(0, max(chi_mean) * 1.2)
    ax.set_xlabel(r"$\langle k \rangle$", fontsize=AXIS_FS)
    ax.set_ylabel(r"$\chi$", fontsize=AXIS_FS)
    ax.set_title("Susceptibility $\\chi$ with fit", fontsize=TITLE_FS)
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend(fontsize=LEGEND_FS)
    ax.tick_params(axis="x", which="both", labelsize=TICK_FS)
    ax.tick_params(axis="y", which="both", labelsize=TICK_FS)
    plt.tight_layout()
    save_figure(fig, "chi_fit.png")
    plt.close(fig)


if __name__ == "__main__":
    main()
