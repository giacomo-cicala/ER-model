from pathlib import Path
import matplotlib.pyplot as plt


PROJECT_ROOT = Path(__file__).resolve().parents[2]
IMAGE_DIRECTORIES = (
    PROJECT_ROOT / "report" / "images",
    PROJECT_ROOT / "presentation" / "images",
)


def save_figure(fig: plt.Figure, filename: str, dpi: int = 300) -> None:
    """Save one figure directly into every document's image directory."""
    for directory in IMAGE_DIRECTORIES:
        directory.mkdir(parents=True, exist_ok=True)
        fig.savefig(directory / filename, dpi=dpi, bbox_inches="tight")
