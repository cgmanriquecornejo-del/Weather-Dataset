import requests
import pandas as pd
from time import sleep

latitude = 41.3874
longitude = 2.1686

start_year = 2016
end_year = 2024

url = "https://archive-api.open-meteo.com/v1/archive"

all_data = []

for year in range(start_year, end_year + 1):

    start_date = f"{year}-01-01"
    end_date = f"{year}-12-31"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start_date,
        "end_date": end_date,
        "hourly": [
            "temperature_2m",
            "relativehumidity_2m",
            "dewpoint_2m",
            "apparent_temperature",
            "precipitation",
            "rain",
            "snowfall",
            "cloudcover",
            "shortwave_radiation",
            "direct_radiation",
            "diffuse_radiation",
            "windspeed_10m",
            "winddirection_10m",
            "windgusts_10m",
            "pressure_msl"
        ],
        "timezone": "Europe/Madrid"
    }

    print(f"Descargando año {year}...")

    response = requests.get(url, params=params)

    if response.status_code != 200:
        print(f"Error en {year}")
        continue

    data = response.json()

    df_year = pd.DataFrame(data["hourly"])
    df_year["time"] = pd.to_datetime(df_year["time"])

    all_data.append(df_year)

    sleep(1)  # evitar saturar API

df = pd.concat(all_data)

# Guardar CSV
df.to_csv("barcelona_weather_2016_2024_hourly.csv", index=False)

# Guardar Parquet
df.to_parquet("barcelona_weather_2016_2024_hourly.parquet", index=False)

print("Descarga completada")
print("Filas totales:", len(df))