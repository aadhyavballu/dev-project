"""
BENGALURU TRAFFIC CONGESTION ANALYSIS

Complete workflow:
Preprocessing + EDA + 26 graphs + CSV reports + 10 insights.

Install:
    pip install pandas numpy matplotlib

Run:
    python bangalore_analysis.py

Dataset:
    bangalore_routes1(1).csv
"""

from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore", category=FutureWarning)

plt.rcParams.update({
    "axes.grid": True,
    "figure.figsize": (8, 5)
})

# ============================================================
# 1. CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

POSSIBLE_FILES = [
    "bangalore_routes1(1).csv",
    "bangalore_routes1.csv",
    "bangalore_routes.csv",
    "bengRoutes1.csv"
]

OUTPUT_DIR = BASE_DIR / "outputs"
CHART_DIR = OUTPUT_DIR / "charts"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
CHART_DIR.mkdir(parents=True, exist_ok=True)

REQUIRED_COLUMNS = [
    "source_location",
    "destination_location",
    "lat_src",
    "lon_src",
    "lat_dest",
    "lon_dest",
    "distance",
    "day_of_week",
    "hour",
    "is_peak",
    "weather",
    "road_capacity",
    "vehicles",
    "speed",
    "signal_time",
    "travel_time"
]

NUMERIC_COLUMNS = [
    "lat_src", "lon_src",
    "lat_dest", "lon_dest",
    "distance", "hour",
    "is_peak", "road_capacity",
    "vehicles", "speed",
    "signal_time", "travel_time"
]

CONTINUOUS_COLUMNS = [
    "distance",
    "road_capacity",
    "vehicles",
    "speed",
    "travel_time"
]

CATEGORICAL_COLUMNS = [
    "source_location",
    "destination_location",
    "day_of_week",
    "weather"
]

DAY_ORDER = ["Weekday", "Weekend"]


# ============================================================
# 2. HELPER FUNCTIONS
# ============================================================

def section(title):
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


def save_chart(filename):
    plt.tight_layout()

    plt.savefig(
        CHART_DIR / filename,
        dpi=250,
        bbox_inches="tight"
    )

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


# ============================================================
# 3. LOAD CSV DATASET
# ============================================================

section("1. LOAD DATASET")

input_file = next(
    (
        BASE_DIR / name
        for name in POSSIBLE_FILES
        if (BASE_DIR / name).is_file()
    ),
    None
)

if input_file is None:

    available_csvs = sorted(
        p.name for p in BASE_DIR.glob("*.csv")
    )

    raise FileNotFoundError(
        "CSV dataset not found.\n"
        "Place bangalore_routes1(1).csv "
        "in the same folder as this Python file.\n"
        f"CSV files found: {available_csvs}"
    )


raw_df = None
last_error = None

for encoding in [
    "utf-8-sig",
    "utf-8",
    "cp1252",
    "latin1"
]:

    try:

        temp = pd.read_csv(
            input_file,
            encoding=encoding
        )

        temp.columns = (
            temp.columns.astype(str)
            .str.replace("\ufeff", "", regex=False)
            .str.strip()
        )

        missing_columns = [
            col for col in REQUIRED_COLUMNS
            if col not in temp.columns
        ]

        if missing_columns:

            raise ValueError(
                "Dataset is missing required columns: "
                + ", ".join(missing_columns)
                + "\nColumns found: "
                + ", ".join(temp.columns)
            )

        raw_df = temp[REQUIRED_COLUMNS].copy()

        break

    except UnicodeDecodeError as error:

        last_error = error


if raw_df is None:

    raise ValueError(
        f"Could not read CSV file: {last_error}"
    )


df = raw_df.copy()

selected_sheet = "CSV dataset"

print("Dataset:", input_file.name)
print("Dataset type:", selected_sheet)
print("Original shape:", df.shape)

print("\nFirst five rows:")
print(df.head())

print("\nData information:")
df.info()


# ============================================================
# 4. STANDARDIZE DATA TYPES
# ============================================================

section("2. DATA TYPE CONVERSION")

for col in CATEGORICAL_COLUMNS:

    df[col] = (
        df[col]
        .astype("string")
        .str.strip()
    )

    df[col] = df[col].replace(
        [
            "",
            " ",
            "NA",
            "N/A",
            "NULL",
            "null",
            "None",
            "-",
            "--"
        ],
        pd.NA
    )


for col in NUMERIC_COLUMNS:

    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    )


print("Numeric and categorical columns standardized.")


# ============================================================
# 5. MISSING VALUES AND DUPLICATES
# ============================================================

section("3. MISSING VALUES AND DUPLICATES")

missing_before = df.isna().sum()

duplicates = int(
    df.duplicated().sum()
)

print("Missing values by column:")
print(missing_before)

print(
    "Total missing cells:",
    int(missing_before.sum())
)

print("Duplicate rows:", duplicates)

df = df.drop_duplicates().copy()


# ============================================================
# 6. INVALID VALUE DETECTION
# ============================================================

section("4. INVALID VALUE DETECTION")

invalid_results = []


def flag_invalid(column, condition, rule):

    mask = condition.fillna(False)

    count = int(mask.sum())

    invalid_results.append({

        "column": column,
        "invalid_count": count,
        "rule": rule

    })

    if count:
        df.loc[mask, column] = np.nan

    print(
        f"{column}: {count} invalid value(s) - {rule}"
    )


# Latitude validation

flag_invalid(
    "lat_src",
    df["lat_src"].notna()
    & ~df["lat_src"].between(-90, 90),
    "Latitude between -90 and 90"
)

flag_invalid(
    "lat_dest",
    df["lat_dest"].notna()
    & ~df["lat_dest"].between(-90, 90),
    "Latitude between -90 and 90"
)


# Longitude validation

flag_invalid(
    "lon_src",
    df["lon_src"].notna()
    & ~df["lon_src"].between(-180, 180),
    "Longitude between -180 and 180"
)

flag_invalid(
    "lon_dest",
    df["lon_dest"].notna()
    & ~df["lon_dest"].between(-180, 180),
    "Longitude between -180 and 180"
)


# Distance validation

flag_invalid(
    "distance",
    df["distance"].notna()
    & (df["distance"] <= 0),
    "Distance must be positive"
)


# Travel time validation

flag_invalid(
    "travel_time",
    df["travel_time"].notna()
    & (df["travel_time"] <= 0),
    "Travel time must be positive"
)


# Hour validation

flag_invalid(
    "hour",
    df["hour"].notna()
    & ~df["hour"].between(0, 23),
    "Hour must be between 0 and 23"
)


# Peak validation

flag_invalid(
    "is_peak",
    df["is_peak"].notna()
    & ~df["is_peak"].isin([0, 1]),
    "Peak flag must be 0 or 1"
)


# Other numeric validation

for col in [
    "road_capacity",
    "vehicles",
    "speed",
    "signal_time"
]:

    flag_invalid(
        col,
        df[col].notna()
        & (df[col] < 0),
        "Value must be non-negative"
    )


pd.DataFrame(
    invalid_results
).to_csv(
    OUTPUT_DIR / "invalid_entries.csv",
    index=False
)


# ============================================================
# 7. MISSING VALUE TREATMENT
# ============================================================

section("5. MISSING VALUE TREATMENT")


# Median imputation

for col in CONTINUOUS_COLUMNS + [
    "lat_src",
    "lon_src",
    "lat_dest",
    "lon_dest"
]:

    if df[col].isna().any():

        median_value = df[col].median()

        if pd.notna(median_value):

            df[col] = df[col].fillna(
                median_value
            )


# Mode imputation for hour and peak

for col in [
    "hour",
    "is_peak"
]:

    if df[col].isna().any():

        modes = df[col].mode(
            dropna=True
        )

        if not modes.empty:

            df[col] = df[col].fillna(
                modes.iloc[0]
            )


# Categorical columns

for col in CATEGORICAL_COLUMNS:

    if df[col].isna().any():

        df[col] = df[col].fillna(
            mode_or_default(df[col])
        )


rows_before_dropna = len(df)

df = df.dropna(
    subset=REQUIRED_COLUMNS
).copy()

rows_removed_missing = (
    rows_before_dropna - len(df)
)

missing_after = df.isna().sum()


print("Missing values after treatment:")
print(missing_after)

print(
    "Rows removed due to remaining missing values:",
    rows_removed_missing
)

print("Cleaned shape:", df.shape)


# Save cleaned datasets

raw_df.head(10).to_csv(
    OUTPUT_DIR / "before_cleaning_sample.csv",
    index=False
)

df.head(10).to_csv(
    OUTPUT_DIR / "after_cleaning_sample.csv",
    index=False
)

df.to_csv(
    OUTPUT_DIR / "cleaned_bengaluru_routes.csv",
    index=False
)


# Missing values comparison

pd.DataFrame({

    "missing_before": missing_before,
    "missing_after": missing_after

}).to_csv(
    OUTPUT_DIR / "missing_values_comparison.csv"
)


# Data quality summary

pd.DataFrame([

    ["Original rows", len(raw_df)],
    ["Original columns", len(raw_df.columns)],
    ["Duplicate rows detected", duplicates],
    ["Rows removed as duplicates", duplicates],
    ["Rows removed after missing treatment", rows_removed_missing],
    ["Final rows", len(df)],
    ["Missing cells before treatment", int(missing_before.sum())],
    ["Missing cells after treatment", int(missing_after.sum())]

], columns=[
    "Metric",
    "Value"

]).to_csv(
    OUTPUT_DIR / "data_quality_summary.csv",
    index=False
)


# ============================================================
# 8. OUTLIER DETECTION USING IQR
# ============================================================

section("6. OUTLIER DETECTION USING IQR")

outlier_rows = []

for col in CONTINUOUS_COLUMNS:

    q1 = df[col].quantile(0.25)

    q3 = df[col].quantile(0.75)

    iqr = q3 - q1

    lower = q1 - 1.5 * iqr

    upper = q3 + 1.5 * iqr

    count = int(
        (
            (df[col] < lower)
            | (df[col] > upper)
        ).sum()
    )

    outlier_rows.append({

        "column": col,
        "Q1": q1,
        "Q3": q3,
        "IQR": iqr,
        "lower_bound": lower,
        "upper_bound": upper,
        "outlier_count": count,
        "outlier_percentage": count / len(df) * 100

    })

    print(
        f"{col}: {count} potential outliers"
    )


pd.DataFrame(
    outlier_rows
).to_csv(
    OUTPUT_DIR / "outlier_summary.csv",
    index=False
)

print(
    "Outliers are flagged for review, not automatically deleted."
)


# ============================================================
# 9. DESCRIPTIVE STATISTICS
# ============================================================

section("7. DESCRIPTIVE STATISTICS")

print(
    df.describe(include="all").T
)

df.describe(
    include="all"
).T.to_csv(
    OUTPUT_DIR / "descriptive_statistics.csv"
)

df[NUMERIC_COLUMNS].describe().T.to_csv(
    OUTPUT_DIR / "numeric_summary.csv"
)


# ============================================================
# 10. PREPARE DATA FOR ANALYSIS
# ============================================================

plot_data = df.sample(
    n=min(20000, len(df)),
    random_state=42
)

observed_days = (
    df["day_of_week"]
    .dropna()
    .astype(str)
    .unique()
    .tolist()
)

ordered_days = [
    day for day in DAY_ORDER
    if day in observed_days
]

ordered_days += [
    day for day in observed_days
    if day not in ordered_days
]


# ============================================================
# 11. UNIVARIATE ANALYSIS - GRAPHS 1 TO 9
# ============================================================

section("8. UNIVARIATE ANALYSIS - GRAPHS 1 TO 9")


# GRAPH 1: Distance distribution

plt.figure(figsize=(8, 5))

plt.hist(
    df["distance"].dropna(),
    bins=30,
    edgecolor="black"
)

plt.title("Distribution of Route Distance")
plt.xlabel("Distance (dataset units)")
plt.ylabel("Frequency")

save_chart("01_distance_distribution.png")


# GRAPH 2: Top source locations

plt.figure(figsize=(10, 6))

df["source_location"].value_counts().head(
    15
).sort_values().plot(kind="barh")

plt.title("Top 15 Source Locations")
plt.xlabel("Number of Records")
plt.ylabel("Source Location")

save_chart("02_source_locations.png")


# GRAPH 3: Top destination locations

plt.figure(figsize=(10, 6))

df["destination_location"].value_counts().head(
    15
).sort_values().plot(kind="barh")

plt.title("Top 15 Destination Locations")
plt.xlabel("Number of Records")
plt.ylabel("Destination Location")

save_chart("03_destination_locations.png")


# GRAPH 4: Travel time distribution

plt.figure(figsize=(8, 5))

plt.hist(
    df["travel_time"].dropna(),
    bins=40,
    edgecolor="black"
)

plt.title("Distribution of Travel Time")
plt.xlabel("Travel Time (dataset units)")
plt.ylabel("Frequency")

save_chart("04_travel_time_distribution.png")


# GRAPH 5: Speed distribution

plt.figure(figsize=(8, 5))

plt.hist(
    df["speed"].dropna(),
    bins=35,
    edgecolor="black"
)

plt.title("Distribution of Vehicle Speed")
plt.xlabel("Speed (dataset units)")
plt.ylabel("Frequency")

save_chart("05_speed_distribution.png")


# GRAPH 6: Vehicle count distribution

plt.figure(figsize=(8, 5))

plt.hist(
    df["vehicles"].dropna(),
    bins=35,
    edgecolor="black"
)

plt.title("Distribution of Vehicle Count")
plt.xlabel("Number of Vehicles")
plt.ylabel("Frequency")

save_chart("06_vehicle_count_distribution.png")


# GRAPH 7: Records by day

plt.figure(figsize=(9, 5))

df["day_of_week"].value_counts().reindex(
    ordered_days
).plot(kind="bar")

plt.title("Number of Route Records by Day")
plt.xlabel("Day of Week")
plt.ylabel("Number of Records")
plt.xticks(rotation=25)

save_chart("07_records_by_day.png")


# GRAPH 8: Weather frequency

plt.figure(figsize=(8, 5))

df["weather"].value_counts().sort_values().plot(
    kind="barh"
)

plt.title("Records by Weather Condition")
plt.xlabel("Number of Records")
plt.ylabel("Weather")

save_chart("08_weather_frequency.png")


# GRAPH 9: Peak vs non-peak records

plt.figure(figsize=(7, 5))

df["is_peak"].map({
    0: "Non-peak",
    1: "Peak"
}).value_counts().reindex(
    ["Non-peak", "Peak"]
).plot(kind="bar")

plt.title("Peak and Non-Peak Route Records")
plt.xlabel("Traffic Period")
plt.ylabel("Number of Records")
plt.xticks(rotation=0)

save_chart("09_peak_vs_nonpeak.png")


# ============================================================
# 12. BIVARIATE ANALYSIS - GRAPHS 10 TO 18
# ============================================================

section("9. BIVARIATE ANALYSIS - GRAPHS 10 TO 18")


# GRAPH 10: Distance vs travel time

plt.figure(figsize=(8, 5))

plt.scatter(
    plot_data["distance"],
    plot_data["travel_time"],
    alpha=0.4,
    s=18
)

plt.title("Distance vs Travel Time")
plt.xlabel("Distance (dataset units)")
plt.ylabel("Travel Time (dataset units)")

save_chart("10_distance_vs_travel_time.png")


# GRAPH 11: Peak vs non-peak travel time

plt.figure(figsize=(8, 5))

plt.boxplot(
    [
        df.loc[
            df["is_peak"] == v,
            "travel_time"
        ].dropna()

        for v in [0, 1]
    ],
    tick_labels=["Non-peak", "Peak"]
)

plt.title("Peak vs Non-Peak Travel Time")
plt.xlabel("Traffic Period")
plt.ylabel("Travel Time (dataset units)")

save_chart("11_peak_vs_travel_time.png")


# GRAPH 12: Speed vs travel time

plt.figure(figsize=(8, 5))

plt.scatter(
    plot_data["speed"],
    plot_data["travel_time"],
    alpha=0.4,
    s=18
)

plt.title("Speed vs Travel Time")
plt.xlabel("Speed (dataset units)")
plt.ylabel("Travel Time (dataset units)")

save_chart("12_speed_vs_travel_time.png")


# GRAPH 13: Vehicles vs speed

plt.figure(figsize=(8, 5))

plt.scatter(
    plot_data["vehicles"],
    plot_data["speed"],
    alpha=0.4,
    s=18
)

plt.title("Vehicle Count vs Speed")
plt.xlabel("Number of Vehicles")
plt.ylabel("Speed (dataset units)")

save_chart("13_vehicles_vs_speed.png")


# GRAPH 14: Weather vs speed

weather_speed_order = (
    df.groupby("weather")["speed"]
    .median()
    .sort_values()
    .index.tolist()
)

plt.figure(figsize=(9, 5))

plt.boxplot(
    [
        df.loc[
            df["weather"] == w,
            "speed"
        ].dropna()

        for w in weather_speed_order
    ],
    tick_labels=weather_speed_order
)

plt.title("Vehicle Speed Across Weather Conditions")
plt.xlabel("Weather")
plt.ylabel("Speed (dataset units)")
plt.xticks(rotation=25)

save_chart("14_weather_vs_speed.png")


# GRAPH 15: Average speed by day

speed_by_day = (
    df.groupby("day_of_week")["speed"]
    .mean()
    .reindex(ordered_days)
)

plt.figure(figsize=(9, 5))

speed_by_day.plot(kind="bar")

plt.title("Average Speed by Day of Week")
plt.xlabel("Day of Week")
plt.ylabel("Average Speed (dataset units)")
plt.xticks(rotation=25)

save_chart("15_average_speed_by_day.png")


# GRAPH 16: Vehicles by hour

vehicles_by_hour = (
    df.groupby("hour")["vehicles"]
    .mean()
    .sort_index()
)

plt.figure(figsize=(10, 5))

vehicles_by_hour.plot(marker="o")

plt.title("Average Vehicle Count by Hour")
plt.xlabel("Hour of Day")
plt.ylabel("Average Number of Vehicles")
plt.xticks(range(24))

save_chart("16_vehicles_by_hour.png")


# GRAPH 17: Travel time by weather

travel_by_weather = (
    df.groupby("weather")["travel_time"]
    .mean()
    .sort_values()
)

plt.figure(figsize=(9, 5))

travel_by_weather.plot(kind="bar")

plt.title("Average Travel Time by Weather")
plt.xlabel("Weather")
plt.ylabel("Average Travel Time (dataset units)")
plt.xticks(rotation=25)

save_chart("17_travel_time_by_weather.png")


# GRAPH 18: Travel time by hour

travel_by_hour = (
    df.groupby("hour")["travel_time"]
    .mean()
    .sort_index()
)

plt.figure(figsize=(10, 5))

travel_by_hour.plot(marker="o")

plt.title("Average Travel Time by Hour")
plt.xlabel("Hour of Day")
plt.ylabel("Average Travel Time (dataset units)")
plt.xticks(range(24))

save_chart("18_travel_time_by_hour.png")


# ============================================================
# 13. MULTIVARIATE ANALYSIS - GRAPHS 19 TO 26
# ============================================================

section("10. MULTIVARIATE ANALYSIS - GRAPHS 19 TO 26")


# GRAPH 19: Correlation heatmap

corr_cols = [
    "distance",
    "hour",
    "road_capacity",
    "vehicles",
    "speed",
    "travel_time"
]

corr_data = df[corr_cols].loc[
    :,
    df[corr_cols].nunique() > 1
]

correlation = corr_data.corr()

correlation.to_csv(
    OUTPUT_DIR / "correlation_matrix.csv"
)

plt.figure(figsize=(10, 7))

heatmap = plt.imshow(
    correlation,
    cmap="coolwarm",
    vmin=-1,
    vmax=1,
    aspect="auto"
)

plt.colorbar(
    heatmap,
    label="Correlation"
)

plt.xticks(
    range(len(correlation.columns)),
    correlation.columns,
    rotation=35,
    ha="right"
)

plt.yticks(
    range(len(correlation.index)),
    correlation.index
)

for row in range(len(correlation.index)):

    for col in range(len(correlation.columns)):

        plt.text(
            col,
            row,
            f"{correlation.iloc[row, col]:.2f}",
            ha="center",
            va="center"
        )

plt.title("Correlation Heatmap of Traffic Variables")

save_chart("19_correlation_heatmap.png")


# GRAPH 20: Day vs hour travel time

day_hour = df.pivot_table(
    index="day_of_week",
    columns="hour",
    values="travel_time",
    aggfunc="mean"
).reindex(ordered_days)

day_hour.to_csv(
    OUTPUT_DIR / "day_hour_travel_time_summary.csv"
)

plt.figure(figsize=(13, 6))

heatmap = plt.imshow(
    day_hour,
    cmap="YlOrRd",
    aspect="auto"
)

plt.colorbar(
    heatmap,
    label="Average travel time"
)

plt.xticks(
    range(len(day_hour.columns)),
    day_hour.columns
)

plt.yticks(
    range(len(day_hour.index)),
    day_hour.index
)

plt.title("Average Travel Time by Day and Hour")
plt.xlabel("Hour of Day")
plt.ylabel("Day of Week")

save_chart("20_day_hour_travel_time_heatmap.png")


# GRAPH 21: Top 15 routes

df["route"] = (
    df["source_location"].astype(str)
    + " to "
    + df["destination_location"].astype(str)
)

route_summary = (
    df.groupby("route")
    .agg(
        record_count=("route", "size"),
        average_distance=("distance", "mean"),
        average_speed=("speed", "mean"),
        average_travel_time=("travel_time", "mean"),
        average_vehicles=("vehicles", "mean")
    )
    .sort_values(
        "record_count",
        ascending=False
    )
    .reset_index()
)

route_summary.to_csv(
    OUTPUT_DIR / "route_wise_analysis.csv",
    index=False
)

route_summary.head(10).to_csv(
    OUTPUT_DIR / "top_10_routes.csv",
    index=False
)

top_routes = (
    route_summary.head(15)
    .sort_values("record_count")
)

plt.figure(figsize=(11, 7))

plt.barh(
    top_routes["route"],
    top_routes["record_count"]
)

plt.title("Top 15 Most Frequently Recorded Routes")
plt.xlabel("Number of Records")
plt.ylabel("Route")

save_chart("21_top_15_routes.png")


# GRAPH 22: Travel time by day and peak status

weekday_peak = df.groupby(
    ["day_of_week", "is_peak"]
)["travel_time"].mean().unstack().reindex(ordered_days)

plt.figure(figsize=(11, 6))

weekday_peak.rename(
    columns={
        0: "Non-peak",
        1: "Peak"
    }
).plot(
    kind="bar",
    ax=plt.gca()
)

plt.title("Average Travel Time by Day and Peak Status")
plt.xlabel("Day of Week")
plt.ylabel("Average Travel Time (dataset units)")
plt.xticks(rotation=25)

save_chart("22_travel_time_by_day_and_peak.png")


# GRAPH 23: Speed by hour and peak status

hour_peak_speed = df.pivot_table(
    index="hour",
    columns="is_peak",
    values="speed",
    aggfunc="mean"
).sort_index()

plt.figure(figsize=(11, 6))

hour_peak_speed.rename(
    columns={
        0: "Non-peak",
        1: "Peak"
    }
).plot(
    marker="o",
    ax=plt.gca()
)

plt.title("Average Speed by Hour and Peak Status")
plt.xlabel("Hour of Day")
plt.ylabel("Average Speed (dataset units)")
plt.xticks(range(24))

save_chart("23_speed_by_hour_and_peak.png")


# GRAPH 24: Travel time by weather and peak status

weather_peak_time = df.pivot_table(
    index="weather",
    columns="is_peak",
    values="travel_time",
    aggfunc="mean"
)

plt.figure(figsize=(10, 6))

weather_peak_time.rename(
    columns={
        0: "Non-peak",
        1: "Peak"
    }
).plot(
    kind="bar",
    ax=plt.gca()
)

plt.title("Average Travel Time by Weather and Peak Status")
plt.xlabel("Weather")
plt.ylabel("Average Travel Time (dataset units)")
plt.xticks(rotation=25)

save_chart("24_travel_time_by_weather_and_peak.png")


# GRAPH 25: Weather vs hour travel time

hour_weather = df.pivot_table(
    index="weather",
    columns="hour",
    values="travel_time",
    aggfunc="mean"
)

hour_weather.to_csv(
    OUTPUT_DIR / "hour_weather_travel_time_summary.csv"
)

plt.figure(figsize=(13, 5))

heatmap = plt.imshow(
    hour_weather,
    cmap="YlOrRd",
    aspect="auto"
)

plt.colorbar(
    heatmap,
    label="Average travel time"
)

plt.xticks(
    range(len(hour_weather.columns)),
    hour_weather.columns
)

plt.yticks(
    range(len(hour_weather.index)),
    hour_weather.index
)

plt.title("Average Travel Time Across Hour and Weather")
plt.xlabel("Hour of Day")
plt.ylabel("Weather")

save_chart("25_hour_weather_travel_time_heatmap.png")


# GRAPH 26: Road capacity vs speed and peak status

capacity_peak_speed = df.pivot_table(
    index="road_capacity",
    columns="is_peak",
    values="speed",
    aggfunc="mean"
).sort_index()

plt.figure(figsize=(11, 6))

capacity_peak_speed.rename(
    columns={
        0: "Non-peak",
        1: "Peak"
    }
).plot(
    kind="bar",
    ax=plt.gca()
)

plt.title("Average Speed by Road Capacity and Peak Status")
plt.xlabel("Road Capacity (dataset values)")
plt.ylabel("Average Speed (dataset units)")
plt.xticks(rotation=0)

save_chart("26_speed_by_road_capacity_and_peak.png")


# ============================================================
# 14. EXPORT SUMMARY TABLES
# ============================================================

section("11. EXPORT SUMMARY TABLES")

peak_weather = (
    df.groupby(
        ["is_peak", "weather"]
    )
    .agg(
        average_travel_time=("travel_time", "mean"),
        median_travel_time=("travel_time", "median"),
        average_speed=("speed", "mean"),
        average_vehicles=("vehicles", "mean"),
        record_count=("travel_time", "size")
    )
    .reset_index()
)

peak_weather.to_csv(
    OUTPUT_DIR / "peak_weather_summary.csv",
    index=False
)

weekday_peak.to_csv(
    OUTPUT_DIR / "weekday_peak_travel_time.csv"
)

hour_peak_speed.to_csv(
    OUTPUT_DIR / "hour_peak_speed.csv"
)

weather_peak_time.to_csv(
    OUTPUT_DIR / "weather_peak_travel_time.csv"
)

capacity_peak_speed.to_csv(
    OUTPUT_DIR / "capacity_peak_speed.csv"
)


# ============================================================
# 15. TEN DATA-DRIVEN INSIGHTS
# ============================================================

section("12. TEN KEY INSIGHTS FROM EXPLORATORY DATA ANALYSIS")

insights = []

insights.append(
    f"1. Dataset coverage: {len(df):,} cleaned records "
    f"and {len(REQUIRED_COLUMNS)} attributes."
)

insights.append(
    f"2. Data quality: {duplicates:,} duplicate rows detected "
    f"and {int(missing_before.sum()):,} missing cells found."
)


# Most frequent source

source_name, source_n = top_category(
    df["source_location"]
)

insights.append(
    f"3. Most frequently recorded source: "
    f"{source_name} ({source_n:,} records)."
)


# Most frequent destination

destination_name, destination_n = top_category(
    df["destination_location"]
)

insights.append(
    f"4. Most frequently recorded destination: "
    f"{destination_name} ({destination_n:,} records)."
)


# Most frequent weather

weather_name, weather_n = top_category(
    df["weather"]
)

insights.append(
    f"5. Most frequent weather category: "
    f"{weather_name} ({weather_n:,} records)."
)


# Peak vs non-peak comparison

peak_means = (
    df.groupby("is_peak")["travel_time"]
    .mean()
)

if 0 in peak_means.index and 1 in peak_means.index:

    nonpeak = float(peak_means.loc[0])

    peak = float(peak_means.loc[1])

    relation = (
        "higher than" if peak > nonpeak
        else "lower than" if peak < nonpeak
        else "equal to"
    )

    insights.append(
        f"6. Peak-period mean travel time is {relation} "
        f"non-peak: {peak:.6f} vs {nonpeak:.6f} dataset units."
    )

else:

    insights.append(
        "6. Peak/non-peak mean travel time could not be compared."
    )


# Highest travel-time hour

hour_name, hour_value = highest_category(
    travel_by_hour
)

insights.append(
    f"7. Hour with highest average travel time: "
    f"{hour_name} ({hour_value:.6f} dataset units)."
    if pd.notna(hour_value)
    else "7. Hourly average travel time unavailable."
)


# Weather with highest travel time

weather_high, weather_value = highest_category(
    travel_by_weather
)

insights.append(
    f"8. Weather category with highest average travel time: "
    f"{weather_high} ({weather_value:.6f} dataset units)."
    if pd.notna(weather_value)
    else "8. Weather-wise average travel time unavailable."
)


# Most frequent route

if not route_summary.empty:

    first_route = route_summary.iloc[0]

    insights.append(
        f"9. Most frequently recorded route: "
        f"{first_route['route']} "
        f"({int(first_route['record_count']):,} records)."
    )

else:

    insights.append(
        "9. Route-wise analysis returned no routes."
    )


# Strongest correlation

if correlation.shape[1] >= 2:

    upper_triangle = correlation.where(
        np.triu(
            np.ones(correlation.shape),
            k=1
        ).astype(bool)
    )

    pairs = upper_triangle.stack()

    if not pairs.empty:

        pair = pairs.abs().idxmax()

        coefficient = float(
            pairs.loc[pair]
        )

        direction = (
            "positive"
            if coefficient > 0
            else "negative"
        )

        insights.append(
            f"10. Strongest absolute linear correlation: "
            f"{pair[0]} and {pair[1]} "
            f"(r={coefficient:.3f}, {direction})."
        )

    else:

        insights.append(
            "10. No usable numeric correlation pairs found."
        )

else:

    insights.append(
        "10. Not enough varying numeric columns for correlation."
    )


# Display insights

for insight in insights:
    print(insight)


# Save insights

with open(
    OUTPUT_DIR / "10_eda_insights.txt",
    "w",
    encoding="utf-8"
) as output_file:

    output_file.write(
        "TEN KEY INSIGHTS FROM EXPLORATORY DATA ANALYSIS\n\n"
    )

    output_file.write(
        "\n".join(insights)
    )

    output_file.write(
        "\n\nNote: Units for travel time, speed, distance "
        "and road capacity are not documented. "
        "Values are shown in original dataset units."
    )


# ============================================================
# 16. FINAL STATUS
# ============================================================

section("ANALYSIS COMPLETED SUCCESSFULLY")

print("Dataset:", input_file)

print("Dataset type:", selected_sheet)

print("Cleaned dataset shape:", df.shape)

print(
    "Graphs generated:",
    len(list(CHART_DIR.glob("*.png")))
)

print(
    "Charts folder:",
    CHART_DIR.resolve()
)

print(
    "Reports folder:",
    OUTPUT_DIR.resolve()
)

print("\nTo open all graphs, run:")
print(r"explorer outputs\charts")

print("\nTen insights are also saved in:")
print(OUTPUT_DIR / "10_eda_insights.txt")

print(
    "\nReminder: travel-time units are undocumented. "
    "Original values are preserved; no hours/minutes conversion is assumed."
)
