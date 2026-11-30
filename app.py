from xml.etree.ElementTree import ParseError

from flask import Flask, jsonify, render_template, request, redirect, url_for, send_from_directory
from requests.exceptions import RequestException

import data_collection
import analysis
import visualization

app = Flask(__name__)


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


# Electric cars are rated in MPGe, where 33.7 kWh counts as one gallon.
KWH_PER_GALLON = 33.7


def fuel_price_for(vehicle, prices, manual_price):
    """Return the price per gallon (or gallon-equivalent) for the car's fuel type."""
    if vehicle["fuel_type"] == "Electricity":
        return prices["Electricity"] * KWH_PER_GALLON
    if manual_price:
        return float(manual_price)
    return prices.get(vehicle["fuel_type"], prices["Regular Gasoline"])


@app.route("/results", methods=["POST"])
def results():
    vehicle1_id = request.form.get("vehicle1_id")
    vehicle2_id = request.form.get("vehicle2_id")
    if not vehicle1_id or not vehicle2_id:
        return redirect(url_for("index"))

    annual_miles = int(request.form.get("annual_miles"))
    manual_price = request.form.get("fuel_price", "")

    try:
        vehicle1 = data_collection.get_vehicle(vehicle1_id)
        vehicle2 = data_collection.get_vehicle(vehicle2_id)
        prices = data_collection.get_fuel_prices()
        price1 = fuel_price_for(vehicle1, prices, manual_price)
        price2 = fuel_price_for(vehicle2, prices, manual_price)
    except (RequestException, ParseError):
        return "Could not load vehicle data. Go back and try again.", 502

    results = analysis.compare_vehicles(vehicle1, vehicle2, annual_miles, price1, price2)
    visualization.create_cost_graph(vehicle1, vehicle2, results)

    return render_template(
        "results.html",
        vehicle1=vehicle1,
        vehicle2=vehicle2,
        results=results,
        manual_price=manual_price,
        kwh_per_gallon=KWH_PER_GALLON,
    )


@app.route("/graphs/<filename>")
def graph(filename):
    return send_from_directory(visualization.GRAPH_FOLDER, filename)


@app.route("/save", methods=["POST"])
def save():
    try:
        vehicle1 = data_collection.get_vehicle(request.form["vehicle1_id"])
        vehicle2 = data_collection.get_vehicle(request.form["vehicle2_id"])
    except (RequestException, ParseError):
        return "Could not save the comparison. Go back and try again.", 502

    data_collection.save_comparison(
        vehicle1,
        vehicle2,
        request.form["annual_miles"],
        request.form["fuel_price"],
    )
    return redirect(url_for("saved"))


@app.route("/saved")
def saved():
    try:
        comparisons = data_collection.load_comparisons()
    except (OSError, KeyError, TypeError, ValueError):
        return render_template("saved.html", load_error=True), 500

    return render_template("saved.html", comparisons=comparisons)


if __name__ == "__main__":
    app.run(debug=True, port=5001)
