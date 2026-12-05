import matplotlib.pyplot as plt
import numpy as np

from source.io_utils import save_figure
from source.inverse_percolation import (
    fit_fc,
    run_simulation,
    theoretical_fc,
)


def main():
    k_list, f_sim, s_norm_all, s_std_all, fc_measured, fc_err = run_simulation(
        n=100000,
        m=20,
    )

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    colormap = plt.cm.viridis(np.linspace(0, 1, len(k_list)))
    for index, k in enumerate(k_list):
        ax1.errorbar(
            f_sim,
            s_norm_all[k],
            yerr=s_std_all[k],
            fmt="-o",
            markersize=2.5,
            linewidth=1.0,
            elinewidth=0.6,
            capsize=1.5,
            color=colormap[index],
            alpha=0.9,
            label=f"$\\langle k \\rangle = {k}$",
        )
    ax1.set_xlabel("Fraction of removed nodes $f$", fontsize=12)
    ax1.set_ylabel("$S(f) / S(0)$", fontsize=12)
    ax1.set_title("Inverse percolation as a function of $\\langle k \\rangle$", fontsize=14)
    ax1.set_xlim(0, 1)
    ax1.set_ylim(0, 1.05)
    ax1.legend(loc="lower left", fontsize=9)
    ax1.grid(True, alpha=0.3)

    fit_result = fit_fc(k_list, fc_measured, fc_err)
    coefficient, coefficient_err, chi2_reduced = fit_result
    ax2.errorbar(
        k_list,
        fc_measured,
        yerr=fc_err,
        fmt="o",
        markersize=6,
        color="darkred",
        label="Data extracted from linear fits",
        capsize=4,
    )
    k_smooth = np.linspace(k_list[0], k_list[-1], 100)
    if np.isfinite(coefficient):
        ax2.plot(
            k_smooth,
            theoretical_fc(k_smooth, coefficient),
            "r--",
            lw=2,
            alpha=0.7,
            label=(
                f"Best fit: $f_c = 1 - {coefficient:.3f}/"
                f"\\langle k \\rangle$ | $\\chi^2_\\nu = {chi2_reduced:.2f}$"
            ),
        )
    ax2.plot(
        k_smooth,
        1 - 1 / k_smooth,
        "k-",
        lw=1.5,
        alpha=0.8,
        label="Exact theory: $f_c = 1 - 1/\\langle k \\rangle$",
    )
    ax2.set_xlabel("Initial mean degree $\\langle k \\rangle$", fontsize=12)
    ax2.set_ylabel("Critical threshold $f_c$", fontsize=12)
    ax2.set_title("Percolation Threshold versus Mean Degree", fontsize=14)
    ax2.legend(fontsize=10)
    ax2.grid(True, alpha=0.3)
    plt.tight_layout()
    save_figure(fig, "inverse_percolation.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.errorbar(
        k_list,
        fc_measured,
        yerr=fc_err,
        fmt="o",
        markersize=6,
        color="darkred",
        label="Data",
        capsize=4,
    )
    if np.isfinite(coefficient):
        ax.plot(
            k_smooth,
            theoretical_fc(k_smooth, coefficient),
            "r--",
            lw=2,
            label=(
                f"Fit: alpha = {coefficient:.3f} +/- {coefficient_err:.3f}"
                f" | chi2_red = {chi2_reduced:.2f}"
            ),
        )
    ax.plot(k_smooth, 1 - 1 / k_smooth, "k-", lw=4, alpha=0.3,
            label="Theory ($N \\to \\infty$)")
    ax.set_xlabel(r"$\langle k \rangle$")
    ax.set_ylabel("$f_c$")
    ax.set_title("Percolation Threshold")
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    save_figure(fig, "threshold.png")
    plt.close(fig)

    print(f"Final fit coefficient: {coefficient:.6f} +/- {coefficient_err:.6f}")
    print(f"Reduced chi-square: {chi2_reduced:.4f}")


if __name__ == "__main__":
    main()
