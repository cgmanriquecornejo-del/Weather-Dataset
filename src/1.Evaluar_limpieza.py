import pandas as pd

# Cargar dataset (puedes usar parquet o csv)
df = pd.read_parquet("data/barcelona_weather_2016_2024_hourly.parquet")

# Si usas CSV en lugar de parquet usa esto:
# df = pd.read_csv("data/barcelona_weather_2016_2024_hourly.csv")

print("Filas:", df.shape[0])
print("Columnas:", df.shape[1])

# Porcentaje de valores nulos por columna
missing_by_column = df.isnull().mean() * 100

print("\nPorcentaje de valores nulos por columna:")
print(missing_by_column.sort_values(ascending=False))

# Calcular porcentaje total de datos vacíos
total_missing = df.isnull().sum().sum()
total_cells = df.shape[0] * df.shape[1]

missing_percentage = (total_missing / total_cells) * 100

print("\nPorcentaje total de datos vacíos en el dataset:")
print(round(missing_percentage, 4), "%")