"""
Matplotlib graph of the fuel cost comparison.
"""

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
    pass
