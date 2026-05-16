from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd


def ensure_dataset(path: Path, seed: int = 42) -> None:
    """
    Creates `dataset/weather_data.csv` if missing.
    The report describes a clean, curated, city-wise Indian weather CSV usable for ML and dashboard rendering.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        return

    rng = np.random.default_rng(seed)

    cities = ["Delhi", "Mumbai", "Jaipur", "Bengaluru", "Kolkata", "Chennai", "Hyderabad", "Pune"]
    seasons = ["Winter", "Summer", "Monsoon", "Autumn"]

    start = date(2024, 1, 1)
    end = date(2025, 12, 31)
    days = (end - start).days + 1

    def season_for(dt: date) -> str:
        # Simple Indian season mapping (demo-friendly)
        m = dt.month
        if m in (12, 1, 2):
            return "Winter"
        if m in (3, 4, 5):
            return "Summer"
        if m in (6, 7, 8, 9):
            return "Monsoon"
        return "Autumn"

    city_baselines = {
        "Delhi": {"base": 24.0, "amp": 10.0, "rain": 12.0},
        "Mumbai": {"base": 27.0, "amp": 4.0, "rain": 18.0},
        "Jaipur": {"base": 26.0, "amp": 11.0, "rain": 10.0},
        "Bengaluru": {"base": 24.0, "amp": 3.0, "rain": 14.0},
        "Kolkata": {"base": 26.0, "amp": 6.0, "rain": 16.0},
        "Chennai": {"base": 28.0, "amp": 4.0, "rain": 12.0},
        "Hyderabad": {"base": 27.0, "amp": 6.0, "rain": 13.0},
        "Pune": {"base": 25.0, "amp": 5.0, "rain": 14.0},
    }

    rows = []
    for city in cities:
        baseline = city_baselines[city]
        for i in range(days):
            dt = start + timedelta(days=i)
            season = season_for(dt)

            # Annual temperature cycle (sinusoid) + city baseline + noise
            day_of_year = dt.timetuple().tm_yday
            seasonal = np.sin((2 * np.pi * (day_of_year - 80)) / 365.25)
            avg_temp = baseline["base"] + baseline["amp"] * seasonal + rng.normal(0, 1.8)

            # Humidity higher in monsoon; generally higher in coastal cities.
            humidity = 55 + (20 if season == "Monsoon" else 0) + rng.normal(0, 7)
            if city in ("Mumbai", "Chennai", "Kolkata"):
                humidity += 8

            # Wind speed (m/s), slightly higher in monsoon.
            wind_speed = 2.5 + (0.8 if season == "Monsoon" else 0.0) + rng.normal(0, 0.6)
            wind_speed = max(0.3, wind_speed)

            # Rainfall: mostly monsoon; occasional showers otherwise.
            rain_mean = baseline["rain"] * (2.2 if season == "Monsoon" else 0.25)
            rainfall_mm = rng.gamma(shape=1.8, scale=rain_mean / 1.8)
            if season != "Monsoon" and rng.random() < 0.6:
                rainfall_mm *= 0.0

            rows.append(
                {
                    "date": dt.isoformat(),
                    "city": city,
                    "season": season,
                    "avg_temp": round(float(avg_temp), 1),
                    "rainfall_mm": round(float(rainfall_mm), 1),
                    "humidity": round(float(np.clip(humidity, 20, 95)), 1),
                    "wind_speed": round(float(np.clip(wind_speed, 0.3, 12)), 1),
                }
            )

    pd.DataFrame(rows).to_csv(path, index=False)

