from xml.etree.ElementTree import ParseError

from flask import Flask, jsonify, render_template, request, redirect, url_for, send_from_directory
from requests.exceptions import RequestException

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

@app.route("/")
def index():
    try:
        years = data_collection.get_years()
    except (RequestException, ParseError):
        years = []

    return render_template("index.html", years=years)


@app.route("/makes/<int:year>")
def makes(year):
    try:
        return jsonify(data_collection.get_makes(year))
    except (RequestException, ParseError):
        return jsonify({"error": "Could not load vehicle makes."}), 502


@app.route("/models/<int:year>")
def models(year):
    make = request.args.get("make", "").strip()
    if not make:
        return jsonify({"error": "Select a make first."}), 400

    try:
        return jsonify(data_collection.get_models(year, make))
    except (RequestException, ParseError):
        return jsonify({"error": "Could not load vehicle models."}), 502


@app.route("/configurations/<int:year>")
def configurations(year):
    make = request.args.get("make", "").strip()
    model = request.args.get("model", "").strip()
    if not make or not model:
        return jsonify({"error": "Select a make and model first."}), 400

    try:
        return jsonify(data_collection.get_options(year, make, model))
    except (RequestException, ParseError):
        return jsonify({"error": "Could not load vehicle configurations."}), 502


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
    try:
        comparisons = data_collection.load_comparisons()
    except (OSError, KeyError, TypeError, ValueError):
        return render_template("saved.html", load_error=True), 500

    return render_template("saved.html", comparisons=comparisons)


if __name__ == "__main__":
    app.run(debug=True)
