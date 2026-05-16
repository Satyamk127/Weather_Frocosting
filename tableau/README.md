# Tableau Integration (Steps)

This project is designed to be used with Tableau directly from the CSV dataset.

## Dataset

- File: `dataset/weather_data.csv`
- Fields:
  - `date`, `city`, `season`, `avg_temp`, `rainfall_mm`, `humidity`, `wind_speed`

## Steps (Recommended)

1. Open Tableau → **Connect** → **Text file** → select `dataset/weather_data.csv`
2. Ensure `date` is detected as Date
3. Create sheets:
   - City-wise temperature trend:
     - Columns: `date` (Month)
     - Rows: `avg_temp` (AVG)
     - Color: `city`
   - Rainfall visualization:
     - Columns: `date` (Month)
     - Rows: `rainfall_mm` (AVG or SUM)
     - Filter: `season`, `city`
   - Season comparison:
     - Rows: `season`
     - Columns: `avg_temp` (AVG)
4. Dashboard:
   - Add filters (City, Season, Date)
   - Add KPI tiles (avg temp, rainfall, humidity)
   - Optional: use `city` as a geographic role (or create a symbol map with city names)

This matches the report’s “Tableau dashboard guidance” requirement.

