import pandas as pd
import requests
import time

# 👉 Coloca aquí tu clave API de Google Maps
API_KEY = "AIzaSyAJnPaj5kFjQ_4wJhGOJOBsf3qSe1EFpiSHtertertec"


# Leer CSV base
df = pd.read_csv("resultados-ESTUDIANTES.csv", sep=";")
print("Columnas encontradas:", df.columns.tolist())

# Crear columnas si no existen
for columna in ["latitud", "longitud", "estado"]:
    if columna not in df.columns:
        df[columna] = ""

# Recorrer las filas y hacer peticiones a la API
for i, row in df.iterrows():
    # Saltar si ya se procesó OK
    if str(row["estado"]).strip().upper() == "OK":
        continue

    # Crear dirección completa en el orden: País, Provincia, Ciudad, Dirección
    partes = [
        str(row["Pais Nacimiento"]).strip(),
        str(row["Provincia Nacimiento"]).strip(),
        str(row["Ciudad Nacimiento"]).strip(),                                                           
        str(row["direccion"]).strip()
    ]

    direccion_completa = ', '.join([p for p in partes if p and p.lower() != 'nan'])

    if not direccion_completa:
        df.at[i, "estado"] = "DIRECCIÓN VACÍA"
        df.to_csv("resultados-ESTUDIANTES.csv", index=False, sep=";")  # Guardar inmediatamente
        continue

    url = f"https://maps.googleapis.com/maps/api/geocode/json?address={direccion_completa}&key={API_KEY}"

    try:
        response = requests.get(url)
        data = response.json()

        if data["status"] == "OK":
            location = data["results"][0]["geometry"]["location"]

            # Solo escribir si antes no había valor en latitud y longitud
            if not str(row["latitud"]).strip():
                df.at[i, "latitud"] = location["lat"]
            if not str(row["longitud"]).strip():
                df.at[i, "longitud"] = location["lng"]

            df.at[i, "estado"] = "OK"
        else:
            df.at[i, "estado"] = data["status"]

        time.sleep(0.1)  # Pausa para no saturar la API

    except Exception as e:
        df.at[i, "estado"] = f"ERROR: {str(e)}"

    # Guardar después de procesar cada fila
    df.to_csv("resultados-ESTUDIANTES-MEJOR.csv", index=False, sep=";")

# Al terminar el procesamiento de todas las filas:
# Convertir puntos a comas en las coordenadas para Excel
df["latitud"] = df["latitud"].astype(str).str.replace('.', ',', regex=False)
df["longitud"] = df["longitud"].astype(str).str.replace('.', ',', regex=False)

# Guardar resultado final
df.to_csv("resultados-ESTUDIANTES.csv", index=False, sep=";")

print("✅ Proceso terminado. Revisa el archivo resultados-ESTUDIANTES.csv")
