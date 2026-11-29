"""
Matplotlib graph of the fuel cost comparison.
"""

import os

import matplotlib

matplotlib.use("Agg")  # no GUI window, needed when running inside Flask
import matplotlib.pyplot as plt

GRAPH_FOLDER = "outputs/graphs"


def create_cost_graph(vehicle1, vehicle2, results, filename="fuel_cost_comparison.png"):
    """
    Make a bar graph of the annual fuel cost of both vehicles, save it in
    GRAPH_FOLDER, and return the file path.

    vehicle1 / vehicle2 are vehicle dictionaries and results is the
    dictionary returned by analysis.compare_vehicles.
    """
    names = [
        f"{vehicle1['year']} {vehicle1['make']} {vehicle1['model']}\n({vehicle1['mpg_combined']} MPG)",
        f"{vehicle2['year']} {vehicle2['make']} {vehicle2['model']}\n({vehicle2['mpg_combined']} MPG)",
    ]
    costs = [results["vehicle1_annual_cost"], results["vehicle2_annual_cost"]]

    fig, ax = plt.subplots(figsize=(7, 5))
    bars = ax.bar(names, costs, color=["#4c72b0", "#dd8452"])

    for bar, cost in zip(bars, costs):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(),
                f"${cost:,.2f}", ha="center", va="bottom")
    ax.set_ylim(0, max(costs) * 1.15)

    ax.set_title(f"Annual Fuel Cost ({results['annual_miles']:,} mi/yr at "
                 f"${results['fuel_price']:.2f}/gal)")
    ax.set_ylabel("Annual Fuel Cost ($)")
    fig.tight_layout()

    os.makedirs(GRAPH_FOLDER, exist_ok=True)
    path = os.path.join(GRAPH_FOLDER, filename)
    fig.savefig(path)
    plt.close(fig)
    return path
