"""Charts. Each function returns a matplotlib Figure so scripts and the dashboard can reuse them."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def plot_gnpa_by_sector(panel):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for sector, g in panel.groupby("sector"):
        ax.plot(g["year"], g["gnpa_ratio"], marker="o", label=sector)
    ax.set_xlabel("Fiscal year (ending)")
    ax.set_ylabel("Gross NPA ratio (%)")
    ax.set_title("Gross NPA ratio by sector")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    return fig


def plot_credit_growth_by_sector(panel):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for sector, g in panel.groupby("sector"):
        ax.plot(g["year"], g["credit_growth"], marker="o", label=sector)
    ax.axhline(0, color="grey", linewidth=0.8)
    ax.set_xlabel("Fiscal year (ending)")
    ax.set_ylabel("Credit growth, y/y (%)")
    ax.set_title("Bank credit growth by sector")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    return fig


def plot_robustness(table):
    """Coefficient on lagged credit growth with 95% confidence intervals, one point per specification."""
    t = table.iloc[::-1].reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.errorbar(
        t["coef"], range(len(t)),
        xerr=[t["coef"] - t["ci_low"], t["ci_high"] - t["coef"]],
        fmt="o", capsize=3,
    )
    ax.axvline(0, color="red", linewidth=0.9, linestyle="--")
    ax.set_yticks(range(len(t)))
    ax.set_yticklabels(t["spec"])
    ax.set_xlabel("Effect of +1pp lagged credit growth on GNPA ratio (pp), 95% CI")
    ax.set_title("Robustness across specifications")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    return fig
