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
    names = []
    for vehicle in (vehicle1, vehicle2):
        unit = "MPGe" if vehicle["fuel_type"] == "Electricity" else "MPG"
        names.append(f"{vehicle['year']} {vehicle['make']} {vehicle['model']}\n"
                     f"({vehicle['mpg_combined']} {unit})")
    costs = [results["vehicle1_annual_cost"], results["vehicle2_annual_cost"]]

    fig, ax = plt.subplots(figsize=(7, 5))
    bars = ax.bar(names, costs, color=["#4c72b0", "#dd8452"])

    for bar, cost in zip(bars, costs):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(),
                f"${cost:,.2f}", ha="center", va="bottom")
    ax.set_ylim(0, max(costs) * 1.15)

    ax.set_title(f"Annual Fuel Cost ({results['annual_miles']:,} miles per year)")
    ax.set_ylabel("Annual Fuel Cost ($)")
    fig.tight_layout()

    os.makedirs(GRAPH_FOLDER, exist_ok=True)
    path = os.path.join(GRAPH_FOLDER, filename)
    fig.savefig(path)
    plt.close(fig)
    return path
