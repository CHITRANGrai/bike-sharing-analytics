# Data dictionary

Rows: 17,379
Date range: 2011-01-01 to 2012-12-31. Each row is one hour.
Missing values: the source file has no blank cells.

| Column | Meaning | Blank cells |
|---|---|---:|
| instant | Source row index. | 0 |
| dteday | Calendar date. | 0 |
| season | Season code. 1 spring, 2 summer, 3 fall, 4 winter. | 0 |
| yr | Source year code. 0 is 2011, 1 is 2012. | 0 |
| mnth | Month number. | 0 |
| hr | Hour of day, 0 to 23. | 0 |
| holiday | 1 if the date is a holiday. | 0 |
| weekday | Weekday code. | 0 |
| workingday | 1 if the date is neither weekend nor holiday. | 0 |
| weathersit | Weather code. 1 clear, 2 mist, 3 light rain, 4 heavy rain. | 0 |
| temp | Temperature scaled by dividing Celsius by 41. | 0 |
| atemp | Feeling temperature scaled by dividing Celsius by 50. | 0 |
| hum | Humidity scaled by dividing by 100. | 0 |
| windspeed | Wind speed scaled by dividing by 67. | 0 |
| casual | Casual rider rentals in the hour. | 0 |
| registered | Registered rider rentals in the hour. | 0 |
| cnt | Total rentals in the hour. | 0 |
| date | Parsed date. | 0 |
| year | Calendar year. | 0 |
| month | Calendar month. | 0 |
| season_label | Season name. | 0 |
| weather_label | Weather name. | 0 |
| day_type | Working day or non-working day. | 0 |
| temp_c | Temperature in Celsius, temp multiplied by 41. | 0 |
