import matplotlib.pyplot as plt
import numpy as np

from source.io_utils import save_figure
from source.inverse_percolation_union_find import fit_fc, run_simulation, theoretical_fc


def main():
    k_list, f_sim_all, s_norm_all, s_std_all, fc_measured, fc_err = run_simulation()
    coefficient, coefficient_err, chi2_reduced = fit_fc(
        k_list, fc_measured, fc_err
    )

    fig, ax = plt.subplots(figsize=(8, 6))
    colormap = plt.cm.viridis(np.linspace(0, 1, len(k_list)))
    for index, k in enumerate(k_list):
        ax.errorbar(
            f_sim_all[k],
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
    ax.set_xlabel("$f$", fontsize=18)
    ax.set_ylabel("$S(f) / S(0)$", fontsize=18)
    ax.set_title("Inverse Percolation", fontsize=20)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1.05)
    ax.legend(loc="upper right", fontsize=14)
    ax.tick_params(axis="both", labelsize=15)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    save_figure(fig, "perc_uf.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.errorbar(
        k_list,
        fc_measured,
        yerr=fc_err,
        fmt="o",
        markersize=6,
        color="darkred",
        label=f"Data (N=10000, M=5)",
        capsize=4,
    )
    k_smooth = np.linspace(k_list[0], k_list[-1], 100)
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
    ax.plot(
        k_smooth,
        1 - 1 / k_smooth,
        "k-",
        lw=4,
        alpha=0.3,
        label="Theory ($N \\to \\infty$)",
    )
    ax.set_xlabel(r"$\langle k \rangle$", fontsize=18)
    ax.set_ylabel("$f_c$", fontsize=18)
    ax.set_title("Percolation Threshold", fontsize=20)
    ax.legend(loc="lower right", fontsize=16)
    ax.tick_params(axis="both", labelsize=15)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    save_figure(fig, "threshold_union_find.png")
    plt.close(fig)

    print(f"Fit coefficient: {coefficient:.6f} +/- {coefficient_err:.6f}")
    print(f"Reduced chi-square: {chi2_reduced:.4f}")


if __name__ == "__main__":
    main()
