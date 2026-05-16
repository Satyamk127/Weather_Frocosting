# WEATHER FORECASTING AND ANALYSIS SYSTEM USING MACHINE LEARNING, R, AND TABLEAU

**Student:** Satyam Keshari  
**Enrollment No.:** 2301330100179  
**Institute:** Noida Institute of Engineering and Technology, Greater Noida  

---

## Index (Table of Contents)

1. Introduction  
2. Problem Statement  
3. Need for the System  
4. Objectives  
5. Scope of the Project  
6. System Flow  
7. Dataset Description  
8. Feature Engineering and Preprocessing  
9. System Architecture  
10. Module Description  
11. Machine Learning Methodology  
12. Frontend Dashboard Design  
13. R and Tableau Integration  
14. Implementation Details  
15. Results and Analysis  
16. Testing and Validation  
17. Advantages  
18. Limitations  
19. Future Scope  
20. Conclusion  

---

## 1. Introduction

This project converts city-wise Indian weather data into an interactive analytics dashboard and predictive insights. It combines a machine learning backend (for forecasting), a Flask API layer, a modern frontend dashboard, and optional reporting integrations via R and Tableau.

## 2. Problem Statement

Many weather sources provide values but not a single integrated system that includes historical trend insight, predictive forecasting, interactive filtering, map visualization, and report-ready analytical outputs.

## 3. Need for the System

Weather analytics supports agriculture, travel, planning, and learning. A unified platform helps convert raw weather records into meaningful insights and forecasts in a demo-friendly local setup.

## 4. Objectives

- Build a city-wise weather dashboard for Indian cities  
- Predict average temperature using ML (regression)  
- Predict rainfall probability using ML  
- Provide filters for city, date, and season  
- Add an interactive map with alert indicators  
- Generate report-ready graphs using R  
- Provide Tableau dashboard guidance  

## 5. Scope of the Project

This system supports local analysis for a selected set of Indian cities using a curated CSV dataset. It is designed for academic demonstration, reporting, and future extension.

## 6. System Flow

**Diagram:** `report/System_Flow_Diagram.png`  

Flow: User selects inputs → Frontend sends request → Flask APIs return payload → ML module prepares features and predictions → UI renders cards, charts, table, and map.

## 7. Dataset Description

**CSV:** `dataset/weather_data.csv`  

Fields:
- `date`: date of observation  
- `city`: Indian city (e.g., Delhi, Mumbai, Jaipur, Bengaluru, Kolkata)  
- `season`: Winter / Summer / Monsoon / Autumn  
- `avg_temp`: average temperature (target for temperature forecast)  
- `rainfall_mm`: rainfall in millimeters  
- `humidity`: humidity percentage  
- `wind_speed`: wind speed  

## 8. Feature Engineering and Preprocessing

- Convert `date` → month and day-of-year  
- Create weekend indicator  
- One-hot encode categorical variables (`city`, `season`)  
- Derive `rainfall_probability` (0–100%) from `rainfall_mm` for dashboard-friendly prediction  

## 9. System Architecture

**Diagram:** `report/System_Architecture_Diagram.png`  

Layered design:
Dataset layer → ML layer → Backend API layer → Frontend dashboard layer → Reporting/Visualization layer (R/Tableau).

## 10. Module Description

- **Frontend module:** `frontend/templates/index.html`, `frontend/static/css/styles.css`, `frontend/static/js/app.js`  
- **Backend module:** `backend/app.py`  
- **Machine Learning module:** `ml_model/service.py`  
- **Dataset module:** `dataset/generator.py`  
- **Reporting module:** `r_scripts/weather_plots.R`, `tableau/README.md`, `report/`  

## 11. Machine Learning Methodology

- **Temperature model:** Linear Regression (simple and explainable)  
- **Rainfall probability model:** Random Forest Regressor (handles non-linear patterns)  
- **Evaluation metrics:** MAE and R² (shown in dashboard via `/api/metadata`)  

## 12. Frontend Dashboard Design

Dashboard includes filters, KPI cards, a trend chart, forecast table, and an interactive Leaflet map. Map supports marker-based city selection and a city search input that activates the selected city.

## 13. R and Tableau Integration

- **R:** `r_scripts/weather_plots.R` generates report graphs (saved into `report/`)  
- **Tableau:** `tableau/README.md` provides steps to build a Tableau dashboard from the same CSV  

## 14. Implementation Details

Flask serves the UI and APIs. ML service loads data at startup, trains models, and returns forecast-ready JSON payloads to the frontend.

## 15. Results and Analysis

System outputs include:
- Current values (avg temp, humidity, wind, rainfall)  
- Next-day and multi-day predictions  
- Alert indicator (Normal/Warning/Danger)  
- Trend lines and forecast table  

Presentation exports:
- `report/Weather_Forecasting_Presentation.pptx`  
- `report/Weather_Forecasting_Presentation.pdf`  

## 16. Testing and Validation

- Validate `/api/metadata` returns cities, seasons, model metrics  
- Validate `/api/dashboard` returns complete dashboard payload  
- Verify UI: filters, chart update, map marker click, search activation  

## 17. Advantages

- Combines ML + backend + frontend + map + R + Tableau in one project  
- Easy to demonstrate in viva with clean modular structure  
- Good for portfolio/presentation due to modern UI  

## 18. Limitations

- Dataset is curated (not live feed)  
- Short-range forecast approach is simplified  
- Map tiles require internet connectivity  

## 19. Future Scope

- Integrate live weather APIs  
- Use larger public datasets  
- Add advanced models (XGBoost/Prophet/LSTM)  
- Add export-to-PDF from dashboard and role-based views  

## 20. Conclusion

This project demonstrates an end-to-end weather analytics and forecasting system that is modular, locally runnable, and presentation-ready, combining ML prediction with a polished dashboard and reporting tooling.

