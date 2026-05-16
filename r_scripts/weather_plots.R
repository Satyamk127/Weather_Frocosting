## Weather Forecasting & Analysis - R graphs (ggplot2)
## Uses the same dataset as the Flask/ML app: dataset/weather_data.csv

library(ggplot2)
library(readr)
library(dplyr)
library(lubridate)

data_path <- file.path("dataset", "weather_data.csv")
df <- read_csv(data_path, show_col_types = FALSE)

df <- df %>%
  mutate(date = ymd(date))

# Temperature trend (city-wise monthly average)
temp_month <- df %>%
  mutate(month = floor_date(date, unit = "month")) %>%
  group_by(city, month) %>%
  summarise(avg_temp = mean(avg_temp, na.rm = TRUE), .groups = "drop")

p1 <- ggplot(temp_month, aes(x = month, y = avg_temp, color = city)) +
  geom_line(linewidth = 1) +
  labs(
    title = "Monthly Average Temperature Trend",
    x = "Month",
    y = "Avg Temp (°C)"
  ) +
  theme_minimal(base_size = 12)

ggsave(filename = file.path("report", "r_temperature_trend.png"), plot = p1, width = 10, height = 5, dpi = 160)

# Rainfall distribution (season-wise)
p2 <- ggplot(df, aes(x = season, y = rainfall_mm, fill = season)) +
  geom_boxplot(outlier_alpha = 0.25) +
  labs(
    title = "Rainfall Distribution by Season",
    x = "Season",
    y = "Rainfall (mm)"
  ) +
  theme_minimal(base_size = 12) +
  theme(legend.position = "none")

ggsave(filename = file.path("report", "r_rainfall_distribution.png"), plot = p2, width = 8, height = 5, dpi = 160)

cat("Saved graphs into report/\\n")

