# CS-122: Final Project | Car Fuel Cost Comparison

## Authors

- Author #1: Sean Tadina
- Author #2: Omar Yassin

## Project Description

Our project is a Flask web app that compares estimated fuel costs for gasoline, diesel, and electric cars. It collects vehicle information, fuel economy ratings, and current fuel and electricity prices from FuelEconomy.gov. Enter your expected annual mileage to see monthly and yearly fuel costs, potential savings, and a bar graph of the annual costs.

## Installation on macOS

You’ll need Python 3.9 or newer and an internet connection to load vehicle data and fuel prices.

1. Open Terminal and clone the repository. If you already cloned it, open that folder in Terminal and start with step 2.

   ```bash
   git clone https://github.com/seantadina/CS-122-Final-Project.git
   cd CS-122-Final-Project
   ```

2. Create and activate a virtual environment.

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install Flask, requests, and Matplotlib.

   ```bash
   python -m pip install -r requirements.txt
   ```

## Running the App

Start the app with the virtual environment activated.

```bash
python app.py
```

Open [the app on port 5001](http://127.0.0.1:5001) in your browser. Press **Ctrl+C** in Terminal to stop it.

## Using the App

1. Choose the year, make, model, and configuration for both cars.
2. Enter your expected annual mileage.
3. Leave the price blank to use the current price for each car’s fuel type. A custom price per gallon applies to gasoline and diesel cars. Electric cars use the current electricity price per kWh.
4. Click **Compare** to see monthly and yearly fuel costs, savings, and a comparison graph.
5. Click **Save comparison** to keep your selections. Open **View saved comparisons** from the home page and click **View** to run a saved comparison again. If you left the price blank, the app uses the current fuel prices when you reopen it.

## Project Components

- The Flask interface has a vehicle selection page, a results page, and a saved comparisons page.
- `data_collection.py` retrieves vehicle details and prices for gasoline, diesel, and electricity. It also saves and loads comparisons in `data/comparisons.csv`. [FuelEconomy.gov Web Services](https://www.fueleconomy.gov/feg/ws/)
- The app uses combined MPG to estimate gallons for gasoline and diesel cars, and MPGe to estimate electricity use in kWh. `analysis.py` calculates annual and monthly costs and savings from those estimates and the fuel prices.
- `visualization.py` uses Matplotlib to plot the annual costs and writes the chart to `outputs/graphs/`.

## Future Improvements

- Estimate fuel costs for a mix of city and highway driving.
- Let users look up fuel prices for their area.
- Store the fuel prices used at the time of a comparison so you can see the original estimate later.
