"""
BENGALURU TRAFFIC CONGESTION ANALYSIS
Complete workflow: preprocessing + EDA + graphs + CSV reports + 10 data-driven insights.

Install:
    pip install pandas numpy matplotlib seaborn openpyxl

Run:
    python bengaluru_traffic_analysis.py

The script checks for bengRoutes1.xlsx, bangalore_routes1.xlsx,
or bangalore_routes.xlsx in the same folder. It automatically selects
a worksheet containing all required columns.

IMPORTANT: The workbook does not document measurement units for travel_time,
speed, distance or road_capacity. Original values are preserved as dataset
units; the script does not assume hours or minutes.
"""

from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

warnings.filterwarnings("ignore", category=FutureWarning)
sns.set_theme(style="whitegrid")

POSSIBLE_FILES = [
    "bengRoutes1.xlsx",
    "bangalore_routes1.xlsx",
    "bangalore_routes.xlsx",
]
PREFERRED_SHEETS = ["bangalore_routes", "bangalore_routes1"]

OUTPUT_DIR = Path("outputs")
CHART_DIR = OUTPUT_DIR / "charts"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
CHART_DIR.mkdir(parents=True, exist_ok=True)

REQUIRED_COLUMNS = [
    "source_location", "destination_location",
    "lat_src", "lon_src", "lat_dest", "lon_dest",
    "distance", "day_of_week", "hour", "is_peak",
    "weather", "road_capacity", "vehicles", "speed",
    "signal_time", "travel_time"
]

NUMERIC_COLUMNS = [
    "lat_src", "lon_src", "lat_dest", "lon_dest",
    "distance", "hour", "is_peak", "road_capacity",
    "vehicles", "speed", "signal_time", "travel_time"
]
CONTINUOUS_COLUMNS = [
    "distance", "road_capacity", "vehicles", "speed", "travel_time"
]
CATEGORICAL_COLUMNS = [
    "source_location", "destination_location", "day_of_week", "weather"
]
DAY_ORDER = [
    "Monday", "Tuesday", "Wednesday", "Thursday",
    "Friday", "Saturday", "Sunday"
]


def section(title):
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


def save_chart(filename):
    plt.tight_layout()
    plt.savefig(CHART_DIR / filename, dpi=250, bbox_inches="tight")
    plt.close()
    print("Saved graph:", filename)


def mode_or_default(series, default="Unknown"):
    modes = series.mode(dropna=True)
    return modes.iloc[0] if not modes.empty else default


def top_category(series):
    counts = series.value_counts(dropna=True)
    if counts.empty:
        return "Not available", 0
    return str(counts.index[0]), int(counts.iloc[0])


def highest_category(series):
    values = series.dropna()
    if values.empty:
        return "Not available", np.nan
    return str(values.idxmax()), float(values.max())
