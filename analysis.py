"""
Fuel cost calculations.

Uses the shared vehicle format described in data_collection.py.
"""


def calculate_annual_cost(mpg, annual_miles, fuel_price):
    """Return the estimated yearly fuel cost in dollars."""
    gallons = annual_miles / mpg
    return round(gallons * fuel_price, 2)


def calculate_monthly_cost(mpg, annual_miles, fuel_price):
    """Return the estimated monthly fuel cost in dollars."""
    return round(calculate_annual_cost(mpg, annual_miles, fuel_price) / 12, 2)


def calculate_savings(cost1, cost2):
    """Return (dollar_savings, percent_savings) between two annual costs."""
    savings = abs(cost1 - cost2)
    higher = max(cost1, cost2)
    if higher == 0:
        return 0.0, 0.0
    percent = savings / higher * 100
    return round(savings, 2), round(percent, 1)


def compare_vehicles(vehicle1, vehicle2, annual_miles, fuel_price):
    """
    Compare two vehicle dictionaries and return a results dictionary:

        {
            "annual_miles": 12000,
            "fuel_price": 3.50,
            "vehicle1_annual_cost": 1312.50,
            "vehicle1_monthly_cost": 109.38,
            "vehicle2_annual_cost": 1448.28,
            "vehicle2_monthly_cost": 120.69,
            "cheaper": "vehicle1",      # or "vehicle2" or "tie"
            "annual_savings": 135.78,
            "percent_savings": 9.4,
        }
    """
    pass
