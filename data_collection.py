"""
Data collection and storage (FuelEconomy.gov API + CSV).

Shared vehicle format
---------------------
Every function that returns a vehicle returns a dictionary like this,
and analysis.py / visualization.py expect the same keys:

    {
        "id": 12345,                      # FuelEconomy.gov vehicle id (int)
        "year": 2023,                     # int
        "make": "Toyota",                 # str
        "model": "Camry",                 # str
        "option": "Auto (S8)",            # str, the configuration
        "mpg_combined": 32.0,             # float
        "fuel_type": "Regular Gasoline",  # str
    }

Fuel prices are returned as a dictionary of price per gallon
(electricity is price per kWh):

    {"Regular Gasoline": 3.50, "Midgrade Gasoline": 4.00, "Premium Gasoline": 4.50,
     "Diesel": 5.70, "Electricity": 0.15}

Saved comparison format (one row per comparison in the CSV)
-----------------------------------------------------------
    {
        "vehicle1": <vehicle dictionary>,
        "vehicle2": <vehicle dictionary>,
        "annual_miles": 12000,
        "fuel_price": 3.50,   # or None to use current gas prices
    }
"""

import csv
from functools import lru_cache
from pathlib import Path
from threading import Lock
from xml.etree import ElementTree

import requests
import urllib3.util.connection

# FuelEconomy.gov's IPv6 address can hang until the timeout on some networks,
# which made every dropdown take ~10 seconds. Use IPv4 only.
urllib3.util.connection.HAS_IPV6 = False

BASE_URL = "https://www.fueleconomy.gov/ws/rest"
COMPARISONS_FILE = Path(__file__).resolve().parent / "data" / "comparisons.csv"
VEHICLE_FIELDS = ("id", "year", "make", "model", "option", "mpg_combined", "fuel_type")
COMPARISON_COLUMNS = (
    [f"vehicle1_{field}" for field in VEHICLE_FIELDS]
    + [f"vehicle2_{field}" for field in VEHICLE_FIELDS]
    + ["annual_miles", "fuel_price"]
)
COMPARISONS_LOCK = Lock()


def _get_xml(path, params=None):
    response = requests.get(f"{BASE_URL}/{path}", params=params, timeout=10)
    response.raise_for_status()
    return ElementTree.fromstring(response.content)


def _get_vehicle_menu(menu_name, params=None):
    menu = _get_xml(f"vehicle/menu/{menu_name}", params)
    return menu.findall("menuItem")


@lru_cache
def get_years():
    """Return the model years available from FuelEconomy.gov."""
    years = []
    for item in _get_vehicle_menu("year"):
        years.append(int(item.findtext("value")))

    return years


@lru_cache
def get_makes(year):
    """Return a list of makes for the given year."""
    makes = []
    for item in _get_vehicle_menu("make", {"year": year}):
        makes.append(item.findtext("value"))

    return makes


@lru_cache
def get_models(year, make):
    """Return a list of models for the given year and make."""
    models = []
    for item in _get_vehicle_menu("model", {"year": year, "make": make}):
        models.append(item.findtext("value"))

    return models


@lru_cache
def get_options(year, make, model):
    """Return a list of (vehicle_id, option_text) for the given car."""
    params = {"year": year, "make": make, "model": model}
    options = []
    for item in _get_vehicle_menu("options", params):
        vehicle_id = int(item.findtext("value"))
        option_text = item.findtext("text")
        options.append((vehicle_id, option_text))

    return options


@lru_cache
def get_vehicle(vehicle_id):
    """Return a vehicle dictionary (see format above) for the given id."""
    vehicle_id = int(vehicle_id)
    record = _get_xml(f"vehicle/{vehicle_id}")

    return {
        "id": int(record.findtext("id")),
        "year": int(record.findtext("year")),
        "make": record.findtext("make"),
        "model": record.findtext("model"),
        "option": record.findtext("trany", ""),
        "mpg_combined": float(record.findtext("comb08")),
        "fuel_type": record.findtext("fuelType1"),
    }


def get_fuel_prices():
    """Return current fuel prices (dollars per gallon, electricity per kWh)."""
    prices = _get_xml("fuelprices")

    return {
        "Regular Gasoline": float(prices.findtext("regular")),
        "Midgrade Gasoline": float(prices.findtext("midgrade")),
        "Premium Gasoline": float(prices.findtext("premium")),
        "Diesel": float(prices.findtext("diesel")),
        "Electricity": float(prices.findtext("electric")),
    }


def save_comparison(vehicle1, vehicle2, annual_miles, fuel_price):
    """Save a comparison to the CSV file."""
    # A blank fuel price means the comparison uses current gas prices.
    row = {"annual_miles": int(annual_miles), "fuel_price": float(fuel_price) if fuel_price else ""}
    for name, vehicle in (("vehicle1", vehicle1), ("vehicle2", vehicle2)):
        for field in VEHICLE_FIELDS:
            row[f"{name}_{field}"] = vehicle[field]

    path = Path(COMPARISONS_FILE)
    with COMPARISONS_LOCK:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=COMPARISON_COLUMNS)
            if csv_file.tell() == 0:
                writer.writeheader()
            writer.writerow(row)


def _read_saved_vehicle(row, name):
    vehicle = {}
    for field in VEHICLE_FIELDS:
        vehicle[field] = row[f"{name}_{field}"]

    vehicle["id"] = int(vehicle["id"])
    vehicle["year"] = int(vehicle["year"])
    vehicle["mpg_combined"] = float(vehicle["mpg_combined"])
    return vehicle


def load_comparisons():
    """Return a list of saved comparisons (see format above)."""
    path = Path(COMPARISONS_FILE)
    comparisons = []
    with COMPARISONS_LOCK:
        if not path.exists():
            return comparisons

        with path.open(newline="", encoding="utf-8") as csv_file:
            for row in csv.DictReader(csv_file):
                comparison = {
                    "vehicle1": _read_saved_vehicle(row, "vehicle1"),
                    "vehicle2": _read_saved_vehicle(row, "vehicle2"),
                    "annual_miles": int(row["annual_miles"]),
                    "fuel_price": float(row["fuel_price"]) if row["fuel_price"] else None,
                }
                comparisons.append(comparison)

    return comparisons
