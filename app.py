from flask import Flask, render_template, request, redirect, url_for, send_from_directory

import data_collection
import analysis
import visualization

app = Flask(__name__)

# Sample data in the shared vehicle format (see data_collection.py).
# Used by the results page until the real functions are connected.
SAMPLE_VEHICLE_1 = {
    "id": 1,
    "year": 2023,
    "make": "Toyota",
    "model": "Camry",
    "option": "Auto (S8)",
    "mpg_combined": 32.0,
    "fuel_type": "Regular Gasoline",
}

SAMPLE_VEHICLE_2 = {
    "id": 2,
    "year": 2023,
    "make": "Honda",
    "model": "Accord",
    "option": "Auto (variable gear ratios)",
    "mpg_combined": 29.0,
    "fuel_type": "Regular Gasoline",
}

SAMPLE_RESULTS = {
    "annual_miles": 12000,
    "fuel_price": 3.50,
    "vehicle1_annual_cost": 1312.50,
    "vehicle1_monthly_cost": 109.38,
    "vehicle2_annual_cost": 1448.28,
    "vehicle2_monthly_cost": 120.69,
    "cheaper": "vehicle1",
    "annual_savings": 135.78,
    "percent_savings": 9.4,
}

SAMPLE_SAVED = [
    {
        "vehicle1": SAMPLE_VEHICLE_1,
        "vehicle2": SAMPLE_VEHICLE_2,
        "annual_miles": 12000,
        "fuel_price": 3.50,
    },
]


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/results", methods=["POST"])
def results():
    # TODO (integration): read the form values, call data_collection and
    # analysis, then build the graph with visualization.
    annual_miles = request.form.get("annual_miles")
    fuel_price = request.form.get("fuel_price")

    return render_template(
        "results.html",
        vehicle1=SAMPLE_VEHICLE_1,
        vehicle2=SAMPLE_VEHICLE_2,
        results=SAMPLE_RESULTS,
    )


@app.route("/graphs/<filename>")
def graph(filename):
    return send_from_directory(visualization.GRAPH_FOLDER, filename)


@app.route("/save", methods=["POST"])
def save():
    # TODO (integration): save the comparison with data_collection.save_comparison.
    return redirect(url_for("saved"))


@app.route("/saved")
def saved():
    # TODO (integration): load saved comparisons from the CSV file.
    return render_template("saved.html", comparisons=SAMPLE_SAVED)


if __name__ == "__main__":
    app.run(debug=True)
