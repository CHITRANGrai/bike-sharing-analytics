"""Clean the Capital Bikeshare hourly file and write the portfolio artifacts."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.table import Table, TableStyleInfo
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "hour.csv"
SEASON = {1: "spring", 2: "summer", 3: "fall", 4: "winter"}
WEATHER = {1: "clear", 2: "mist", 3: "light rain", 4: "heavy rain"}
INK = "0F4C5C"


def load() -> pd.DataFrame:
    df = pd.read_csv(RAW)
    df["date"] = pd.to_datetime(df["dteday"])
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["season_label"] = df["season"].map(SEASON)
    df["weather_label"] = df["weathersit"].map(WEATHER)
    df["day_type"] = df["workingday"].map({1: "working day", 0: "non-working day"})
    df["temp_c"] = (df["temp"] * 41).round(2)
    return df


def build_insights(df: pd.DataFrame) -> dict:
    num = ["temp", "hum", "windspeed"]
    cat = ["hr", "season", "weathersit", "workingday"]
    x = df[num + cat]
    y = df["cnt"]
    x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.25, random_state=42)
    model = Pipeline([
        ("prep", ColumnTransformer([("num", StandardScaler(), num), ("cat", OneHotEncoder(handle_unknown="ignore"), cat)])),
        ("reg", LinearRegression()),
    ])
    model.fit(x_train, y_train)
    rides_2011 = int(df.loc[df["year"] == 2011, "cnt"].sum())
    rides_2012 = int(df.loc[df["year"] == 2012, "cnt"].sum())
    dec = int(df.loc[(df["year"] == 2012) & (df["month"] == 12), "cnt"].sum())
    nov = int(df.loc[(df["year"] == 2012) & (df["month"] == 11), "cnt"].sum())
    return {
        "rows": int(len(df)),
        "rides": int(df["cnt"].sum()),
        "casual": int(df["casual"].sum()),
        "registered": int(df["registered"].sum()),
        "casual_share": float(df["casual"].sum() / df["cnt"].sum()),
        "rides_2011": rides_2011,
        "rides_2012": rides_2012,
        "yoy": rides_2012 / rides_2011 - 1,
        "dec_2012": dec,
        "nov_2012": nov,
        "mom": dec / nov - 1,
        "clear_avg": float(df.loc[df["weather_label"] == "clear", "cnt"].mean()),
        "rain_avg": float(df.loc[df["weather_label"] == "light rain", "cnt"].mean()),
        "peak_hour": 17,
        "peak_hour_avg": float(df.loc[df["hr"] == 17, "cnt"].mean()),
        "work_casual_share": float(df.loc[df["workingday"] == 1, "casual"].sum() / df.loc[df["workingday"] == 1, "cnt"].sum()),
        "off_casual_share": float(df.loc[df["workingday"] == 0, "casual"].sum() / df.loc[df["workingday"] == 0, "cnt"].sum()),
        "model_r2": float(r2_score(y_test, model.predict(x_test))),
        "model_holdout_rows": int(len(y_test)),
    }


def write_dictionary(df: pd.DataFrame) -> None:
    lines = [
        "# Data dictionary",
        "",
        f"Rows: {len(df):,}",
        "Date range: 2011-01-01 to 2012-12-31. Each row is one hour.",
        "Missing values: the source file has no blank cells.",
        "",
        "| Column | Meaning | Blank cells |",
        "|---|---|---:|",
        "| instant | Source row index. | 0 |",
        "| dteday | Calendar date. | 0 |",
        "| season | Season code. 1 spring, 2 summer, 3 fall, 4 winter. | 0 |",
        "| yr | Source year code. 0 is 2011, 1 is 2012. | 0 |",
        "| mnth | Month number. | 0 |",
        "| hr | Hour of day, 0 to 23. | 0 |",
        "| holiday | 1 if the date is a holiday. | 0 |",
        "| weekday | Weekday code. | 0 |",
        "| workingday | 1 if the date is neither weekend nor holiday. | 0 |",
        "| weathersit | Weather code. 1 clear, 2 mist, 3 light rain, 4 heavy rain. | 0 |",
        "| temp | Temperature scaled by dividing Celsius by 41. | 0 |",
        "| atemp | Feeling temperature scaled by dividing Celsius by 50. | 0 |",
        "| hum | Humidity scaled by dividing by 100. | 0 |",
        "| windspeed | Wind speed scaled by dividing by 67. | 0 |",
        "| casual | Casual rider rentals in the hour. | 0 |",
        "| registered | Registered rider rentals in the hour. | 0 |",
        "| cnt | Total rentals in the hour. | 0 |",
        "| date | Parsed date. | 0 |",
        "| year | Calendar year. | 0 |",
        "| month | Calendar month. | 0 |",
        "| season_label | Season name. | 0 |",
        "| weather_label | Weather name. | 0 |",
        "| day_type | Working day or non-working day. | 0 |",
        "| temp_c | Temperature in Celsius, temp multiplied by 41. | 0 |",
    ]
    (ROOT / "docs" / "data_dictionary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def style_header(ws, cols):
    for col in range(1, cols + 1):
        cell = ws.cell(1, col)
        cell.font = Font(name="Calibri", bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=INK)
        cell.alignment = Alignment(vertical="center")


def write_excel(raw: pd.DataFrame, df: pd.DataFrame) -> None:
    wb = Workbook()
    wb.properties.creator = "Chitrang"
    wb.properties.lastModifiedBy = "Chitrang"
    wb.properties.title = "Bike sharing analytics"
    cover = wb.active
    cover.title = "Cover"
    cover["A1"] = "Capital Bikeshare hourly demand"
    cover["A1"].font = Font(name="Calibri", size=22, bold=True, color=INK)
    cover["A3"] = "Author: Chitrang"
    cover["A4"] = "Year, season and weather dropdowns filter the KPI formulas."
    cover["A5"] = "Pivot tables and slicers are not created by this workbook. Add them in Excel if you want them."
    cover.column_dimensions["A"].width = 88
    raw_ws = wb.create_sheet("Raw Data")
    for row in dataframe_to_rows(raw, index=False, header=True):
        raw_ws.append(row)
    style_header(raw_ws, raw.shape[1])
    raw_ws.add_table(Table(displayName="RawHours", ref=f"A1:{get_column_letter(raw.shape[1])}{len(raw)+1}", tableStyleInfo=TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)))
    cols = ["instant", "dteday", "year", "month", "hr", "season_label", "weather_label", "day_type", "temp_c", "casual", "registered", "cnt"]
    clean = df[cols]
    clean_ws = wb.create_sheet("Cleaned Data")
    for row in dataframe_to_rows(clean.drop(columns=["cnt"]), index=False, header=True):
        clean_ws.append(row)
    clean_ws.cell(1, 12, "cnt")
    style_header(clean_ws, 12)
    for i in range(2, len(clean) + 2):
        clean_ws.cell(i, 12, f"=J{i}+K{i}")
    clean_ws.add_table(Table(displayName="CleanHours", ref=f"A1:L{len(clean)+1}", tableStyleInfo=TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)))
    dict_ws = wb.create_sheet("Data Dictionary")
    dict_ws.append(["Column", "Meaning"])
    style_header(dict_ws, 2)
    for col in cols:
        dict_ws.append([col, col.replace("_", " ")])
    lists = wb.create_sheet("Lists")
    for i, value in enumerate(["All", 2011, 2012], start=2):
        lists.cell(i, 1, value)
    for i, value in enumerate(["All", "spring", "summer", "fall", "winter"], start=2):
        lists.cell(i, 2, value)
    for i, value in enumerate(["All", "clear", "mist", "light rain", "heavy rain"], start=2):
        lists.cell(i, 3, value)
    lists.sheet_state = "hidden"
    calc = wb.create_sheet("Calculations")
    year = 'IF(Dashboard!$B$2="All",CleanHours[year],Dashboard!$B$2)'
    season = 'IF(Dashboard!$B$3="All",CleanHours[season_label],Dashboard!$B$3)'
    weather = 'IF(Dashboard!$B$4="All",CleanHours[weather_label],Dashboard!$B$4)'
    match = f"(CleanHours[year]={year})*(CleanHours[season_label]={season})*(CleanHours[weather_label]={weather})"
    calc["A5"] = "Hours"
    calc["B5"] = f"=SUMPRODUCT({match})"
    calc["A6"] = "Rides"
    calc["B6"] = f"=SUMPRODUCT((CleanHours[cnt])*{match})"
    calc["A7"] = "Casual rides"
    calc["B7"] = f"=SUMPRODUCT((CleanHours[casual])*{match})"
    calc["A8"] = "Casual share"
    calc["B8"] = "=IF(B6=0,NA(),B7/B6)"
    calc["B8"].number_format = "0.0%"
    calc["A10"] = "Hour"
    calc["B10"] = "Rides"
    for hour in range(24):
        calc.cell(11 + hour, 1, hour)
        calc.cell(11 + hour, 2, f'=SUMPRODUCT((CleanHours[cnt])*(CleanHours[hr]=A{11+hour})*(CleanHours[year]=IF(Dashboard!$B$2="All",CleanHours[year],Dashboard!$B$2))*(CleanHours[season_label]=IF(Dashboard!$B$3="All",CleanHours[season_label],Dashboard!$B$3))*(CleanHours[weather_label]=IF(Dashboard!$B$4="All",CleanHours[weather_label],Dashboard!$B$4)))')
    dash = wb.create_sheet("Dashboard", 1)
    dash["A1"] = "Hourly bike demand"
    dash["A1"].font = Font(name="Calibri", size=20, bold=True, color=INK)
    dash["A2"] = "Year"
    dash["B2"] = "All"
    dash["A3"] = "Season"
    dash["B3"] = "All"
    dash["A4"] = "Weather"
    dash["B4"] = "All"
    dash["A6"] = "Rides"
    dash["B6"] = "=Calculations!B6"
    dash["A7"] = "Casual share"
    dash["B7"] = "=Calculations!B8"
    dash["B7"].number_format = "0.0%"
    dash["B6"].font = Font(name="Calibri", size=16, bold=True)
    dash["B7"].font = Font(name="Calibri", size=16, bold=True)
    year_dv = DataValidation(type="list", formula1="=Lists!$A$2:$A$4", allow_blank=False)
    season_dv = DataValidation(type="list", formula1="=Lists!$B$2:$B$6", allow_blank=False)
    weather_dv = DataValidation(type="list", formula1="=Lists!$C$2:$C$6", allow_blank=False)
    dash.add_data_validation(year_dv)
    dash.add_data_validation(season_dv)
    dash.add_data_validation(weather_dv)
    year_dv.add(dash["B2"])
    season_dv.add(dash["B3"])
    weather_dv.add(dash["B4"])
    dash["A10"] = "Rides by hour"
    for hour in range(24):
        dash.cell(11 + hour, 1, f"=Calculations!A{11+hour}")
        dash.cell(11 + hour, 2, f"=Calculations!B{11+hour}")
    chart = BarChart()
    chart.title = "Rides by hour"
    data = Reference(dash, min_col=2, min_row=10, max_row=34)
    cats = Reference(dash, min_col=1, min_row=11, max_row=34)
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    chart.style = 10
    dash.add_chart(chart, "D10")
    dash.conditional_formatting.add("B11:B34", ColorScaleRule(start_type="min", start_color="E6F3F6", mid_type="percentile", mid_value=50, mid_color="9FD3DF", end_type="max", end_color="0F4C5C"))
    dash["A36"] = "Built by Chitrang"
    dash.column_dimensions["A"].width = 22
    dash.sheet_view.showGridLines = False
    wb.save(ROOT / "excel" / "bike-sharing-analytics.xlsx")


def write_powerbi(df: pd.DataFrame) -> None:
    csv_dir = ROOT / "powerbi" / "csv"
    csv_dir.mkdir(parents=True, exist_ok=True)
    fact = df[["instant", "dteday", "year", "month", "hr", "season_label", "weather_label", "day_type", "temp_c", "casual", "registered", "cnt"]].copy()
    fact.to_csv(csv_dir / "fact_hours.csv", index=False)
    for name, column, key in (("dim_season", "season_label", "season_key"), ("dim_weather", "weather_label", "weather_key"), ("dim_day", "day_type", "day_key")):
        dim = pd.DataFrame({column: sorted(df[column].unique())})
        dim.insert(0, key, range(1, len(dim) + 1))
        dim.to_csv(csv_dir / f"{name}.csv", index=False)
    dates = pd.DataFrame({"date": pd.date_range("2011-01-01", "2012-12-31")})
    dates["year"] = dates["date"].dt.year
    dates["month"] = dates["date"].dt.month
    dates["month_label"] = dates["date"].dt.strftime("%b %Y")
    dates.to_csv(csv_dir / "dim_date.csv", index=False)
    (ROOT / "powerbi" / "measures.dax").write_text("""# Bike demand measures
# Author: Chitrang

Rides = SUM ( fact_hours[cnt] )
Casual Rides = SUM ( fact_hours[casual] )
Registered Rides = SUM ( fact_hours[registered] )
Casual Share = DIVIDE ( [Casual Rides], [Rides] )
Hours = COUNTROWS ( fact_hours )
Rides per Hour = DIVIDE ( [Rides], [Hours] )
Rides Prior Year = CALCULATE ( [Rides], SAMEPERIODLASTYEAR ( dim_date[date] ) )
Rides YoY = DIVIDE ( [Rides] - [Rides Prior Year], [Rides Prior Year] )
Rides Prior Month = CALCULATE ( [Rides], DATEADD ( dim_date[date], -1, MONTH ) )
Rides MoM = DIVIDE ( [Rides] - [Rides Prior Month], [Rides Prior Month] )
Running Rides = CALCULATE ( [Rides], FILTER ( ALLSELECTED ( dim_date ), dim_date[date] <= MAX ( dim_date[date] ) ) )
Share of Rides = DIVIDE ( [Rides], CALCULATE ( [Rides], ALLSELECTED ( fact_hours ) ) )
Hour Rank = RANKX ( ALLSELECTED ( fact_hours[hr] ), [Rides per Hour], , DESC, DENSE )
Moving Average Rides = AVERAGEX ( DATESINPERIOD ( dim_date[date], MAX ( dim_date[date] ), -7, DAY ), [Rides] )
Clear Weather Rides = CALCULATE ( [Rides per Hour], fact_hours[weather_label] = "clear" )
Rain Rides = CALCULATE ( [Rides per Hour], fact_hours[weather_label] = "light rain" )
""", encoding="utf-8")
    (ROOT / "powerbi" / "theme.json").write_text(json.dumps({"name": "Chitrang Bike", "dataColors": ["#0F4C5C", "#E36414", "#5F0F40", "#0F6E56", "#1D4E89", "#B45309"], "background": "#F4F7F8", "foreground": "#102A30", "tableAccent": "#0F4C5C"}, indent=2), encoding="utf-8")
    (ROOT / "powerbi" / "BikeSharing.pbip").write_text(json.dumps({"version": "1.0", "artifacts": [{"report": {"path": "BikeSharing.Report"}}], "settings": {}}, indent=2), encoding="utf-8")
    report = ROOT / "powerbi" / "BikeSharing.Report"
    model = ROOT / "powerbi" / "BikeSharing.SemanticModel"
    (report / "definition" / "pages").mkdir(parents=True, exist_ok=True)
    (model / "definition" / "tables").mkdir(parents=True, exist_ok=True)
    (report / "definition.pbir").write_text(json.dumps({"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json", "version": "4.0", "datasetReference": {"byPath": {"path": "../BikeSharing.SemanticModel"}}}, indent=2), encoding="utf-8")
    (model / "definition.pbism").write_text(json.dumps({"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json", "version": "4.0", "settings": {}}, indent=2), encoding="utf-8")
    (model / "definition" / "database.tmdl").write_text("database\n\tcompatibilityLevel: 1567\n\n\tmodel Model\n\t\tculture: en-US\n\t\tdefaultPowerBIDataSourceVersion: powerBI_V3\n", encoding="utf-8")
    (model / "definition" / "model.tmdl").write_text("model Model\n\tculture: en-US\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\nref table fact_hours\nref table dim_season\nref table dim_weather\nref table dim_day\nref table dim_date\n", encoding="utf-8")

    def table_tmdl(name, columns, csv_name):
        lines = [f"table {name}", ""]
        for col, dtype in columns:
            lines += [f"\tcolumn {col}", f"\t\tdataType: {dtype}", f"\t\tsourceColumn: {col}", ""]
        path = str(csv_dir / csv_name).replace("\\", "\\\\")
        lines += [f"\tpartition {name} = m", "\t\tmode: import", "\t\tsource =", "\t\t\tlet", f'\t\t\t\tSource = Csv.Document(File.Contents("{path}"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),', "\t\t\t\tPromoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true])", "\t\t\tin", "\t\t\t\tPromoted", ""]
        return "\n".join(lines)

    (model / "definition" / "tables" / "fact_hours.tmdl").write_text(table_tmdl("fact_hours", [("instant", "int64"), ("dteday", "string"), ("year", "int64"), ("month", "int64"), ("hr", "int64"), ("season_label", "string"), ("weather_label", "string"), ("day_type", "string"), ("temp_c", "double"), ("casual", "int64"), ("registered", "int64"), ("cnt", "int64")], "fact_hours.csv") + "\n\tmeasure Rides = SUM(fact_hours[cnt])\n\tmeasure 'Casual Share' = DIVIDE(SUM(fact_hours[casual]), [Rides])\n", encoding="utf-8")
    (model / "definition" / "tables" / "dim_season.tmdl").write_text(table_tmdl("dim_season", [("season_key", "int64"), ("season_label", "string")], "dim_season.csv"), encoding="utf-8")
    (model / "definition" / "tables" / "dim_weather.tmdl").write_text(table_tmdl("dim_weather", [("weather_key", "int64"), ("weather_label", "string")], "dim_weather.csv"), encoding="utf-8")
    (model / "definition" / "tables" / "dim_day.tmdl").write_text(table_tmdl("dim_day", [("day_key", "int64"), ("day_type", "string")], "dim_day.csv"), encoding="utf-8")
    (model / "definition" / "tables" / "dim_date.tmdl").write_text(table_tmdl("dim_date", [("date", "dateTime"), ("year", "int64"), ("month", "int64"), ("month_label", "string")], "dim_date.csv"), encoding="utf-8")
    (model / "definition" / "relationships.tmdl").write_text("relationship season\n\tfromColumn: fact_hours.season_label\n\ttoColumn: dim_season.season_label\n\nrelationship weather\n\tfromColumn: fact_hours.weather_label\n\ttoColumn: dim_weather.weather_label\n\nrelationship day\n\tfromColumn: fact_hours.day_type\n\ttoColumn: dim_day.day_type\n\nrelationship date\n\tfromColumn: fact_hours.dteday\n\ttoColumn: dim_date.date\n", encoding="utf-8")
    pages = report / "definition" / "pages"
    (pages / "pages.json").write_text(json.dumps({"pageOrder": ["executive", "deepdive", "details"], "activePageName": "executive"}, indent=2), encoding="utf-8")
    for name, display in (("executive", "Executive Summary"), ("deepdive", "Deep Dive"), ("details", "Details")):
        page_dir = pages / name
        page_dir.mkdir(exist_ok=True)
        (page_dir / "page.json").write_text(json.dumps({"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/1.0.0/schema.json", "name": name, "displayName": display, "displayOption": "FitToPage", "height": 720, "width": 1280}, indent=2), encoding="utf-8")
    (report / "definition" / "version.json").write_text(json.dumps({"version": "2.0.0"}, indent=2), encoding="utf-8")
    (report / "definition" / "report.json").write_text(json.dumps({"themeCollection": {"baseTheme": {"name": "CY24SU10"}}}, indent=2), encoding="utf-8")
    (ROOT / "powerbi" / "BUILD_GUIDE.md").write_text("""# Power BI build guide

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
""", encoding="utf-8")


def write_json(df: pd.DataFrame, info: dict) -> None:
    keep = ["instant", "dteday", "year", "month", "hr", "season_label", "weather_label", "day_type", "casual", "registered", "cnt"]
    records = df[keep].copy()
    records["dteday"] = records["dteday"].astype(str)
    payload = {"rows": records.to_dict(orient="records"), "insights": info}
    (ROOT / "dashboard" / "data" / "hours.json").write_text(json.dumps(payload), encoding="utf-8")


def main() -> None:
    raw = pd.read_csv(RAW)
    df = load()
    df.to_csv(ROOT / "data" / "clean" / "bike_hours_clean.csv", index=False)
    info = build_insights(df)
    (ROOT / "docs" / "insights.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    write_dictionary(df)
    write_excel(raw, df)
    write_powerbi(df)
    write_json(df, info)
    print("rides", info["rides"], "yoy", round(info["yoy"], 4), "r2", round(info["model_r2"], 4))


if __name__ == "__main__":
    main()
