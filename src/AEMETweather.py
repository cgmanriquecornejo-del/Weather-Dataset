import requests
import pandas as pd
import time
import os
from datetime import datetime, timedelta

# 1. CONFIGURACIÓN
api_key = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJjZ21hbnJpcXVlY29ybmVqb0BnbWFpbC5jb20iLCJqdGkiOiI3N2UxMGVjYi0yZDk5LTRlNGMtYTZlYS1jMmJmMDE3NTFjMjMiLCJpc3MiOiJBRU1FVCIsImlhdCI6MTc3MjgxNDQxMSwidXNlcklkIjoiNzdlMTBlY2ItMmQ5OS00ZTRjLWE2ZWEtYzJiZjAxNzUxYzIzIiwicm9sZSI6IiJ9.IV2Le4usLLBYUCvU1EsKJ3sQi7-LjZ4rTdK6Vz7106s"
estaciones = ["0201D"]

fecha_inicio_total = datetime(2016, 1, 1)
fecha_fin_total = datetime(2025, 12, 31)

headers = {'cache-control': "no-cache"}
all_data = [] 

if not os.path.exists('data'):
    os.makedirs('data')

# 2. BUCLE DE EXTRACCIÓN (Con gestión de errores y reintentos)
for id_estacion in estaciones:
    current_date = fecha_inicio_total
    print(f"\n>>> PROCESANDO ESTACIÓN: {id_estacion} <<<")
    
    while current_date < fecha_fin_total:
        next_date = current_date + timedelta(days=7)
        if next_date > fecha_fin_total:
            next_date = fecha_fin_total
        
        f_ini_str = current_date.strftime("%Y-%m-%dT00:00:00UTC")
        f_fin_str = next_date.strftime("%Y-%m-%dT23:59:59UTC")
        
        url_recurso = f"https://opendata.aemet.es/opendata/api/valores/climatologicos/horarios/datos/fechaini/{f_ini_str}/fechafin/{f_fin_str}/estacion/{id_estacion}"
        
        try:
            response = requests.get(url_recurso, params={"api_key": api_key}, headers=headers)
            info = response.json()
            estado = info.get('estado')
            descripcion = info.get('descripcion', '')

            if estado == 200:
                url_datos = info.get('datos')
                time.sleep(0.5) 
                res_datos = requests.get(url_datos)
                if res_datos.status_code == 200:
                    batch = res_datos.json()
                    all_data.extend(batch)
                    print(f"[{id_estacion}] {current_date.strftime('%Y-%m-%d')} | OK: {len(batch)} filas")
                time.sleep(2.5)

            elif estado == 429 or "Límite de peticiones" in descripcion:
                print(f"\n[!] LÍMITE EXCEDIDO. Esperando 60s para reintentar {f_ini_str}...")
                time.sleep(60)
                continue 

            else:
                print(f"[{id_estacion}] Salto en {f_ini_str}: {descripcion}")
                time.sleep(1)

        except Exception as e:
            print(f"Error: {e}. Reintentando...")
            time.sleep(10)
            continue

        current_date = next_date + timedelta(seconds=1)

# 3. PROCESAMIENTO DINÁMICO Y DIAGNÓSTICO
if all_data:
    df = pd.json_normalize(all_data)
    
    # Limpieza de fechas y números
    if 'fecha' in df.columns:
        df['fecha'] = pd.to_datetime(df['fecha'])
    
    cols_id = ['fecha', 'indicativo', 'nombre', 'provincia', 'altitud', 'unidad']
    cols_meteo = [c for c in df.columns if c not in cols_id]

    for col in cols_meteo:
        df[col] = pd.to_numeric(df[col].astype(str).str.replace(',', '.'), errors='coerce')

    # --- NUEVO: DIAGNÓSTICO DE CALIDAD ---
    print("\n" + "="*50)
    print("REPORTE DE CALIDAD DE DATOS (PORCENTAJE DE NULOS)")
    print("="*50)
    
    # Calculamos el % de nulos por estación para las variables principales
    for est in df['indicativo'].unique():
        df_est = df[df['indicativo'] == est]
        null_report = (df_est[cols_meteo].isnull().sum() / len(df_est)) * 100
        print(f"\nEstación {est}:")
        print(null_report[null_report > 0].round(2).to_string() or "¡Datos 100% completos!")
    
    # Guardar
    df = df.sort_values(['indicativo', 'fecha'])
    nombre_archivo = "data/barcelona_completo_diagnostico.csv"
    df.to_csv(nombre_archivo, index=False, encoding='utf-8-sig')
    print(f"\nArchivo guardado: {nombre_archivo}")