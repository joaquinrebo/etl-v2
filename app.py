from flask import Flask, render_template, request, send_file
from datetime import datetime
from rapidfuzz import process
import csv
import os

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "output"
LOG_FOLDER = "logs"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)
os.makedirs(LOG_FOLDER, exist_ok=True)

FAMOSOS = [
    "Albert Einstein",
    "William Shakespeare",
    "Isaac Newton",
    "Leonardo da Vinci",
    "Marie Curie",
    "Neil Armstrong",
    "George Washington",
    "Napoleon Bonaparte",
    "Vincent van Gogh",
    "Mahatma Gandhi"
]

# -----------------------------------
# LOG
# -----------------------------------

def escribir_log(mensaje):

    fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(
        "logs/log.txt",
        "a",
        encoding="utf-8"
    ) as log:

        log.write(f"[{fecha}] {mensaje}\n")

# -----------------------------------
# FUZZY MATCH
# -----------------------------------

def corregir_nombre(nombre):

    resultado = process.extractOne(
        nombre,
        FAMOSOS
    )

    if resultado and resultado[1] >= 80:
        return resultado[0]

    return nombre

# -----------------------------------
# NORMALIZAR FECHA
# -----------------------------------

def normalizar_fecha(fecha):

    formatos = [
        "%Y/%m/%d",
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%d-%m-%Y"
    ]

    for formato in formatos:

        try:

            fecha_obj = datetime.strptime(
                fecha.strip(),
                formato
            )

            fecha_chile = fecha_obj.strftime(
                "%d-%m-%Y"
            )

            return fecha_chile, fecha_obj

        except:
            pass

    return "DESCONOCIDA", None

# -----------------------------------
# CALCULAR EDAD
# -----------------------------------

def calcular_edad(fecha):

    hoy = datetime.now()

    edad = hoy.year - fecha.year

    if (hoy.month, hoy.day) < (fecha.month, fecha.day):
        edad -= 1

    return edad

# -----------------------------------
# DATASET 1
# FAMOSOS
# -----------------------------------

def procesar_famosos(ruta):

    resultados = []

    with open(
        ruta,
        "r",
        encoding="utf-8"
    ) as file:

        lineas = file.readlines()

    registros = set()

    for linea in lineas:

        if " - " not in linea:
            continue

        try:

            partes = linea.strip().split(" - ")

            nombre_original = partes[0]
            fecha_original = partes[1]

            nombre = corregir_nombre(
                nombre_original
            )

            fecha_normalizada, fecha_obj = normalizar_fecha(
                fecha_original
            )

            if fecha_obj:

                edad = calcular_edad(
                    fecha_obj
                )

                hoy = datetime.now()

                cumple = (
                    hoy.day == fecha_obj.day and
                    hoy.month == fecha_obj.month
                )

            else:

                edad = "N/A"
                cumple = False

            registro = (
                nombre,
                fecha_normalizada,
                edad,
                "SI" if cumple else "NO"
            )

            if registro not in registros:

                registros.add(registro)

                escribir_log(
                    f"FAMOSO NORMALIZADO: "
                    f"{nombre_original} -> {nombre}"
                )

        except Exception as e:

            escribir_log(
                f"ERROR FAMOSOS: {str(e)}"
            )

    resultados = sorted(registros)

    with open(
        "output/famosos_normalizados.csv",
        "w",
        newline="",
        encoding="utf-8"
    ) as csvfile:

        writer = csv.writer(csvfile)

        writer.writerow([
            "Nombre",
            "Fecha",
            "Edad",
            "Cumpleaños"
        ])

        for fila in resultados:
            writer.writerow(fila)

    return resultados

# -----------------------------------
# DATASET 2
# LUGARES
# -----------------------------------

def procesar_lugares(ruta):

    lugares = []
    direcciones = []
    geos = []

    registros_unicos = set()

    with open(
        ruta,
        "r",
        encoding="utf-8"
    ) as file:

        lineas = file.readlines()

    for i, linea in enumerate(lineas):

        try:

            linea = linea.strip()

            # ignorar vacías
            if not linea:
                continue

            partes = linea.split(";")

            # validar columnas
            if len(partes) < 3:

                escribir_log(
                    f"LINEA INVALIDA: {linea}"
                )

                continue

            nombre = partes[0].strip()
            direccion = partes[1].strip()
            geo = partes[2].strip()

            clave = (
                nombre,
                direccion,
                geo
            )

            # eliminar duplicados
            if clave in registros_unicos:

                escribir_log(
                    f"DUPLICADO ELIMINADO: {nombre}"
                )

                continue

            registros_unicos.add(clave)

            # -------------------------
            # LUGARES
            # -------------------------

            lugares.append([
                len(lugares)+1,
                nombre
            ])

            # -------------------------
            # GEO
            # -------------------------

            geos.append([
                len(geos)+1,
                geo
            ])

            # -------------------------
            # DIRECCIONES
            # -------------------------

            direccion_partes = direccion.split(",")

            calle = (
                direccion_partes[0].strip()
                if len(direccion_partes) >= 1
                else "N/A"
            )

            ciudad = (
                direccion_partes[-2].strip()
                if len(direccion_partes) >= 2
                else "N/A"
            )

            pais = (
                direccion_partes[-1].strip()
                if len(direccion_partes) >= 1
                else "N/A"
            )

            direcciones.append([
                len(direcciones)+1,
                calle,
                "N/A",
                ciudad,
                pais
            ])

            escribir_log(
                f"LUGAR NORMALIZADO: {nombre}"
            )

        except Exception as e:

            escribir_log(
                f"ERROR LUGARES: {str(e)}"
            )

            continue

    # -------------------------
    # EXPORTAR CSV
    # -------------------------

    with open(
        "output/lugares.csv",
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "ID",
            "Lugar"
        ])

        writer.writerows(lugares)

    with open(
        "output/georeferencias.csv",
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "ID",
            "Georeferencia"
        ])

        writer.writerows(geos)

    with open(
        "output/direcciones.csv",
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "ID",
            "Nombre_Calle",
            "Numero_Calle",
            "Ciudad_Estado_Provincia",
            "Pais"
        ])

        writer.writerows(direcciones)

    escribir_log(
        "DATASET LUGARES PROCESADO"
    )

    return lugares

# -----------------------------------
# HOME
# -----------------------------------

@app.route("/", methods=["GET", "POST"])

def index():

    resultados = []
    tipo = ""

    if request.method == "POST":

        archivo = request.files["archivo"]

        tipo = request.form["tipo"]

        if archivo:

            ruta = os.path.join(
                UPLOAD_FOLDER,
                archivo.filename
            )

            archivo.save(ruta)

            escribir_log(
                f"ARCHIVO CARGADO: {archivo.filename}"
            )

            if tipo == "famosos":

                resultados = procesar_famosos(ruta)

            elif tipo == "lugares":

                resultados = procesar_lugares(ruta)

    return render_template(
        "index.html",
        resultados=resultados,
        tipo=tipo
    )

# -----------------------------------
# DESCARGAS
# -----------------------------------

@app.route("/download/<archivo>")

def download(archivo):

    ruta = f"output/{archivo}"

    return send_file(
        ruta,
        as_attachment=True
    )

# -----------------------------------
# MAIN
# -----------------------------------

if __name__ == "__main__":
    app.run(debug=True)
