# Power BI build guide

Author: Chitrang

This package is generated and NOT verified. Open `BikeSharing.pbip` in Power BI Desktop and save a `.pbix` yourself. No `.pbix` file is included.

## Relationships

- fact_hours[season_label] to dim_season[season_label]
- fact_hours[weather_label] to dim_weather[weather_label]
- fact_hours[day_type] to dim_day[day_type]
- fact_hours[dteday] to dim_date[date]. Mark dim_date[date] as a date column before the time-intelligence measures will calculate.

## Executive Summary

Cards: Rides, Casual Share, Rides YoY, Rides MoM. Line chart of month and rides. Column chart of hour and rides per hour. Slicers: year, season, weather.

## Deep Dive

Matrix of season and weather with rides, casual share and rides per hour. Line chart of date and moving average rides.

## Details

Table of dteday, hr, season, weather, casual, registered, cnt.
