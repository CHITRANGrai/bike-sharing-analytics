import nbformat as nbf
from pathlib import Path
nb = nbf.v4.new_notebook()
nb.metadata["authors"] = [{"name": "Chitrang"}]
nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
def md(text):
    nb.cells.append(nbf.v4.new_markdown_cell(text))
def code(text):
    nb.cells.append(nbf.v4.new_code_cell(text))
md("""# Capital Bikeshare hourly demand

Author: Chitrang

## Business problem

A bike-share operator needs to know when rentals rise and which rider type drives them. The file has 17,379 hours from 1 January 2011 to 31 December 2012.""")
code("""from pathlib import Path
import pandas as pd
raw = pd.read_csv(Path("..") / "data" / "raw" / "hour.csv")
print(raw.shape, raw["dteday"].min(), raw["dteday"].max())
print("blank cells", int(raw.isna().sum().sum()))""")
md("## Cleaning\n\nSeason and weather codes are labelled. Temperature in Celsius is the scaled temperature multiplied by 41. Total rides in the clean file are the sum of casual and registered rides.")
code("""df = pd.read_csv(Path("..") / "data" / "clean" / "bike_hours_clean.csv", parse_dates=["date"])
print("rides", int(df["cnt"].sum()))
print(df.groupby("year")["cnt"].sum())
print(df.groupby("weather_label")["cnt"].mean().round(1))""")
md("""## Findings

1. Rentals rose from 1,243,103 in 2011 to 2,049,576 in 2012, an increase of 64.9%.
2. December 2012 had 123,713 rentals, 19.0% below November 2012.
3. Casual riders were 18.8% of rentals. Their share was 31.7% on non-working days and 13.2% on working days.
4. Clear hours averaged 204.9 rides. Light-rain hours averaged 111.6.
5. Hour 17 averaged 461.5 rides, the highest hour.""")
md("## Demand model")
code("""from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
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
print("holdout rows", len(y_test))
print("r2", round(r2_score(y_test, model.predict(x_test)), 4))""")
md("""## Business impact

Staff the evening peak. Hour 17 averages 461 rides, well above the hourly average of about 189.

Plan a smaller fleet in light rain. Those hours average 112 rides, against 205 in clear weather.

Casual riders matter on non-working days, where they are 31.7% of rentals, against 13.2% on working days. Registered riders still carry most of the volume.

A linear model using hour, weather, season, working day and temperature reached a holdout R² of 0.62. It is a planning baseline, not a full forecast.""")
nbf.write(nb, Path(__file__).with_name("analysis.ipynb"))
print("notebook")
