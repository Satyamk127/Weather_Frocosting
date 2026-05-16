from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from dataset.generator import ensure_dataset


@dataclass(frozen=True)
class ModelMetrics:
    mae: float
    r2: float


class WeatherMLService:
    """
    Implements the report's ML module:
    - Feature engineering: month, day_of_year, weekend; one-hot for city/season
    - Targets:
      - avg_temp (Linear Regression)
      - rainfall_probability (Random Forest Regressor) derived from rainfall_mm
    - Forecasting: multi-day ahead rows synthesized from city/season historical averages.
    """

    def __init__(self, dataset_path: Path):
        self.dataset_path = Path(dataset_path)
        ensure_dataset(self.dataset_path)

        self.df = self._load_dataset(self.dataset_path)
        self._train_models()

    def get_metadata(self) -> dict:
        return {
            "cities": sorted(self.df["city"].unique().tolist()),
            "seasons": sorted(self.df["season"].unique().tolist()),
            "date_range": {
                "min": self.df["date"].min().date().isoformat(),
                "max": self.df["date"].max().date().isoformat(),
            },
            "model_metrics": {
                "temperature": {"mae": round(self.temp_metrics.mae, 2), "r2": round(self.temp_metrics.r2, 2)},
                "rainfall_probability": {"mae": round(self.rain_metrics.mae, 2), "r2": round(self.rain_metrics.r2, 2)},
            },
        }

    def get_dashboard_payload(self, city: str, season: str, selected_date: date | None, days: int) -> dict:
        city = city.strip()
        season = season.strip()
        days = int(np.clip(days, 1, 14))

        subset = self.df[(self.df["city"] == city) & (self.df["season"] == season)].copy()
        if subset.empty:
            raise ValueError("Unknown city/season combination.")

        subset = subset.sort_values("date")
        if selected_date is None:
            selected_row = subset.iloc[-1]
        else:
            match = subset[subset["date"].dt.date == selected_date]
            selected_row = match.iloc[-1] if not match.empty else subset.iloc[-1]

        start_dt = (pd.Timestamp(selected_row["date"]).date()) + timedelta(days=1)
        forecast_df = self._build_forecast_frame(city=city, season=season, start_date=start_dt, days=days)

        temp_pred = self.temp_model.predict(forecast_df[self.feature_columns])
        rain_pred = self.rain_model.predict(forecast_df[self.feature_columns])

        forecast_df = forecast_df.assign(
            predicted_avg_temp=np.round(temp_pred, 1),
            predicted_rainfall_probability=np.clip(np.round(rain_pred, 1), 0, 100),
        )

        current = {
            "date": pd.Timestamp(selected_row["date"]).date().isoformat(),
            "avg_temp": float(np.round(selected_row["avg_temp"], 1)),
            "humidity": float(np.round(selected_row["humidity"], 1)),
            "wind_speed": float(np.round(selected_row["wind_speed"], 1)),
            "rainfall_mm": float(np.round(selected_row["rainfall_mm"], 1)),
            "rainfall_probability": float(np.round(selected_row["rainfall_probability"], 1)),
        }

        kpis = {
            "predicted_avg_temp_next_day": float(forecast_df.iloc[0]["predicted_avg_temp"]),
            "predicted_rainfall_probability_next_day": float(forecast_df.iloc[0]["predicted_rainfall_probability"]),
            "alert_level": self._alert_level(
                predicted_temp=float(forecast_df.iloc[0]["predicted_avg_temp"]),
                predicted_rain_prob=float(forecast_df.iloc[0]["predicted_rainfall_probability"]),
            ),
        }

        trend = {
            "labels": [d.date().isoformat() for d in forecast_df["date"].tolist()],
            "predicted_avg_temp": forecast_df["predicted_avg_temp"].tolist(),
            "predicted_rainfall_probability": forecast_df["predicted_rainfall_probability"].tolist(),
        }

        table = forecast_df[["date", "predicted_avg_temp", "predicted_rainfall_probability"]].copy()
        table["date"] = table["date"].dt.date.astype(str)

        map_payload = self._map_payload(active_season=season)

        return {
            "inputs": {
                "city": city,
                "season": season,
                "selected_date": selected_date.isoformat() if selected_date else None,
                "forecast_days": days,
            },
            "current": current,
            "kpis": kpis,
            "trend": trend,
            "forecast_table": table.to_dict(orient="records"),
            "model_metrics": self.get_metadata()["model_metrics"],
            "map": map_payload,
        }

    def _load_dataset(self, path: Path) -> pd.DataFrame:
        df = pd.read_csv(path)
        df["date"] = pd.to_datetime(df["date"])
        df["city"] = df["city"].astype(str)
        df["season"] = df["season"].astype(str)

        df["month"] = df["date"].dt.month
        df["day_of_year"] = df["date"].dt.dayofyear
        df["is_weekend"] = (df["date"].dt.weekday >= 5).astype(int)

        df["rainfall_probability"] = self._derive_rain_probability(df["rainfall_mm"].astype(float))
        return df

    def _derive_rain_probability(self, rainfall_mm: pd.Series) -> pd.Series:
        # Simple, explainable transformation suitable for academic demos.
        # ~0mm -> 0%, 25mm -> 50%, 50mm -> 100% (clipped).
        return np.clip((rainfall_mm / 50.0) * 100.0, 0, 100)

    @property
    def feature_columns(self) -> list[str]:
        return ["city", "season", "month", "day_of_year", "is_weekend", "humidity", "wind_speed"]

    def _train_models(self) -> None:
        X = self.df[self.feature_columns]

        categorical = ["city", "season"]
        numeric = ["month", "day_of_year", "is_weekend", "humidity", "wind_speed"]

        preprocessor = ColumnTransformer(
            transformers=[
                ("cat", OneHotEncoder(handle_unknown="ignore"), categorical),
                ("num", "passthrough", numeric),
            ]
        )

        # Temperature model (Linear Regression)
        y_temp = self.df["avg_temp"].astype(float)
        X_train, X_test, y_train, y_test = train_test_split(X, y_temp, test_size=0.2, random_state=42)
        self.temp_model = Pipeline([("prep", preprocessor), ("model", LinearRegression())])
        self.temp_model.fit(X_train, y_train)
        y_pred = self.temp_model.predict(X_test)
        self.temp_metrics = ModelMetrics(mae=float(mean_absolute_error(y_test, y_pred)), r2=float(r2_score(y_test, y_pred)))

        # Rain probability model (Random Forest Regressor)
        y_rain = self.df["rainfall_probability"].astype(float)
        X_train, X_test, y_train, y_test = train_test_split(X, y_rain, test_size=0.2, random_state=42)
        self.rain_model = Pipeline(
            [("prep", preprocessor), ("model", RandomForestRegressor(n_estimators=250, random_state=42))]
        )
        self.rain_model.fit(X_train, y_train)
        y_pred = self.rain_model.predict(X_test)
        self.rain_metrics = ModelMetrics(mae=float(mean_absolute_error(y_test, y_pred)), r2=float(r2_score(y_test, y_pred)))

    def _build_forecast_frame(self, city: str, season: str, start_date: date, days: int) -> pd.DataFrame:
        hist = self.df[(self.df["city"] == city) & (self.df["season"] == season)].copy()
        humidity_mean = float(hist["humidity"].mean())
        wind_mean = float(hist["wind_speed"].mean())

        rows = []
        for d in range(days):
            dt = start_date + timedelta(days=d)
            ts = pd.Timestamp(dt)
            rows.append(
                {
                    "date": ts,
                    "city": city,
                    "season": season,
                    "month": ts.month,
                    "day_of_year": int(ts.dayofyear),
                    "is_weekend": int(ts.weekday() >= 5),
                    "humidity": humidity_mean,
                    "wind_speed": wind_mean,
                }
            )
        return pd.DataFrame(rows)

    def _alert_level(self, predicted_temp: float, predicted_rain_prob: float) -> str:
        if predicted_rain_prob >= 70 or predicted_temp >= 40:
            return "danger"
        if predicted_rain_prob >= 40 or predicted_temp >= 34:
            return "warning"
        return "normal"

    def _map_payload(self, active_season: str) -> dict:
        city_coords = {
            "Delhi": {"lat": 28.6139, "lon": 77.2090},
            "Mumbai": {"lat": 19.0760, "lon": 72.8777},
            "Jaipur": {"lat": 26.9124, "lon": 75.7873},
            "Bengaluru": {"lat": 12.9716, "lon": 77.5946},
            "Kolkata": {"lat": 22.5726, "lon": 88.3639},
            "Chennai": {"lat": 13.0827, "lon": 80.2707},
            "Hyderabad": {"lat": 17.3850, "lon": 78.4867},
            "Pune": {"lat": 18.5204, "lon": 73.8567},
        }

        cities = sorted(self.df["city"].unique().tolist())
        cards = []
        today = self.df["date"].max().date()
        for city in cities:
            subset = self.df[(self.df["city"] == city) & (self.df["season"] == active_season)].copy()
            subset = subset.sort_values("date")
            if subset.empty:
                continue
            selected_row = subset.iloc[-1]
            start_dt = today + timedelta(days=1)
            forecast_df = self._build_forecast_frame(city=city, season=active_season, start_date=start_dt, days=1)
            temp = float(np.round(self.temp_model.predict(forecast_df[self.feature_columns])[0], 1))
            rain = float(np.clip(np.round(self.rain_model.predict(forecast_df[self.feature_columns])[0], 1), 0, 100))
            coords = city_coords.get(city)
            cards.append(
                {
                    "city": city,
                    "season": active_season,
                    "lat": coords["lat"] if coords else None,
                    "lon": coords["lon"] if coords else None,
                    "current_avg_temp": float(np.round(selected_row["avg_temp"], 1)),
                    "predicted_avg_temp": temp,
                    "predicted_rainfall_probability": rain,
                    "alert_level": self._alert_level(temp, rain),
                }
            )
        return {"active_season": active_season, "cards": cards}
