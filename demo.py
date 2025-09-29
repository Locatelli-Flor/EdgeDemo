import gspread
from oauth2client.service_account import ServiceAccountCredentials
import time
import threading
import random
import matplotlib.pyplot as plt

# ---------- CONFIGURACIÓN ----------
SHEET_ID = "1RKdDvKpItSQ21CWLwva5n_PmlxHBwdMKlXSTVYFPEPU"
JSON_FILE = "service_account.json"

scope = ["https://spreadsheets.google.com/feeds",
         "https://www.googleapis.com/auth/drive"]

creds = ServiceAccountCredentials.from_json_keyfile_name(JSON_FILE, scope)
client = gspread.authorize(creds)

sheet = client.open_by_key(SHEET_ID)
cloud_sheet = sheet.worksheet("Cloud_Raw")
edge_sheet = sheet.worksheet("Edge_Processed")

# ---------- VARIABLES PARA COMPARACIÓN ----------
cloud_times = []
edge_times = []
cloud_rows = 0
edge_rows = 0

# ---------- FUNCIONES ----------
def get_sensor_data():
    """Simular datos de sensores que cambian"""
    return round(random.uniform(20, 30), 2)

def process_edge_block(data_list):
    """Procesar datos localmente (Edge)"""
    return sum(data_list) / len(data_list)

# ---------- HILOS ----------
def upload_raw():
    """Hilo Cloud: subir todos los datos crudos"""
    global cloud_rows
    print("Hilo Cloud - Subiendo datos crudos...")
    for _ in range(50):
        value = get_sensor_data()
        start_time = time.time()
        cloud_sheet.append_row([value])
        elapsed = time.time() - start_time
        cloud_times.append(elapsed)
        cloud_rows += 1
        time.sleep(0.1)

def upload_edge():
    """Hilo Edge: procesar en bloques y subir promedio"""
    global edge_rows
    print("Hilo Edge - Procesando en bloques...")
    data_block = []
    for i in range(50):
        value = get_sensor_data()
        data_block.append(value)
        if len(data_block) == 10:
            avg_local = process_edge_block(data_block)
            start_time = time.time()
            edge_sheet.append_row([avg_local])
            elapsed = time.time() - start_time
            edge_times.append(elapsed)
            edge_rows += 1
            data_block = []
        time.sleep(0.1)

# ---------- EJECUCIÓN SIMULTÁNEA ----------
t1 = threading.Thread(target=upload_raw)
t2 = threading.Thread(target=upload_edge)

start_demo = time.time()
t1.start()
t2.start()
t1.join()
t2.join()
total_demo = time.time() - start_demo

print("\nDemo completada.")
print(f"Cloud: {cloud_rows} filas enviadas, tiempo total: {sum(cloud_times):.2f}s")
print(f"Edge: {edge_rows} filas enviadas, tiempo total: {sum(edge_times):.2f}s")
print(f"Tiempo total demo: {total_demo:.2f}s")

# ---------- GRÁFICO COMPARATIVO ----------
plt.figure(figsize=(8,5))
plt.bar(["Cloud", "Edge"], [sum(cloud_times), sum(edge_times)], color=['red', 'green'])
plt.ylabel("Tiempo total de subida (s)")
plt.title("Comparación de tiempo: Cloud vs Edge")
plt.show()

plt.figure(figsize=(8,5))
plt.bar(["Cloud", "Edge"], [cloud_rows, edge_rows], color=['red', 'green'])
plt.ylabel("Cantidad de filas enviadas")
plt.title("Comparación de cantidad de datos enviados: Cloud vs Edge")
plt.show()