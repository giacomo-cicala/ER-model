import matplotlib.pyplot as plt
import numpy as np

from source.io_utils import save_figure
from source.theory import theoretical_s_chi


def main():
    k_theory = np.linspace(0, 5, 1000)
    s_theory, chi_theory = zip(
        *(theoretical_s_chi(k) for k in k_theory)
    )

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.plot(k_theory, s_theory, color="tab:blue", linewidth=2.5)
    ax.axvline(x=1.0, color="red", linestyle="--", alpha=0.5)
    ax.set_xlabel(r"$\langle k \rangle$", fontsize=12)
    ax.set_ylabel("$S$", fontsize=12)
    ax.set_title("Order Parameter", fontsize=14)
    ax.set_ylim(0, 1.05)
    ax.grid(True, linestyle=":", alpha=0.7)
    plt.tight_layout()
    save_figure(fig, "S_theory.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.plot(
        k_theory,
        chi_theory,
        color="tab:orange",
        linewidth=2.5,
        label=r"Susceptibility $\chi$",
    )
    ax.axvline(
        x=1.0,
        color="red",
        linestyle="--",
        alpha=0.5,
        label=r"Critical point $\langle k \rangle = 1$",
    )
    ax.set_xlabel(r"Mean degree $\langle k \rangle$", fontsize=12)
    ax.set_ylabel(r"Susceptibility $\chi$", fontsize=12)
    ax.set_title("Susceptibility", fontsize=14)
    ax.set_ylim(0, 20)
    ax.grid(True, linestyle=":", alpha=0.7)
    ax.legend(loc="upper right", fontsize=11)
    plt.tight_layout()
    save_figure(fig, "chi_theory.png")
    plt.close(fig)


if __name__ == "__main__":
    main()
