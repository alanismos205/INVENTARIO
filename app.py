from flask import Flask, render_template, request, redirect, send_from_directory
import json
import os

app = Flask(__name__)

CARPETA_ARCHIVOS = "archivos"
os.makedirs(CARPETA_ARCHIVOS, exist_ok=True)


# -------- PAGINA INICIAL --------

@app.route("/")
def inicio():
    return redirect("/menu")


@app.route("/menu")
def menu():
    return render_template("menu.html")


# -------- INVENTARIO --------

def cargar_inventario():
    try:
        with open("inventario.json", "r") as archivo:
            return json.load(archivo)
    except:
        return {"equipos": []}


def guardar_inventario(datos):
    with open("inventario.json", "w") as archivo:
        json.dump(datos, archivo, indent=4)


@app.route("/inventario")
def inventario():

    datos = cargar_inventario()
    equipos = datos["equipos"]

    nombre = request.args.get("nombre", "").lower()
    modelo = request.args.get("modelo", "").lower()
    marca = request.args.get("marca", "").lower()
    serie = request.args.get("serie", "").lower()
    activo = request.args.get("activo", "").lower()
    centro = request.args.get("centro", "").lower()
    ubicacion = request.args.get("ubicacion", "").lower()

    filtrados = []

    for equipo in equipos:

        if nombre and nombre not in equipo["nombre"].lower():
            continue
        if modelo and modelo not in equipo["modelo"].lower():
            continue
        if marca and marca not in equipo["marca"].lower():
            continue
        if serie and serie not in equipo["serie"].lower():
            continue
        if activo and activo not in equipo["activo"].lower():
            continue
        if centro and centro not in equipo["centro"].lower():
            continue
        if ubicacion and ubicacion not in equipo["ubicacion"].lower():
            continue

        filtrados.append(equipo)

    return render_template("inventario.html", equipos=filtrados)


# -------- REGISTRAR EQUIPO --------

@app.route("/registrar_equipo", methods=["POST"])
def registrar_equipo():

    datos = cargar_inventario()

    nuevo = {
        "id": len(datos["equipos"]),
        "nombre": request.form["nombre"],
        "modelo": request.form["modelo"],
        "marca": request.form["marca"],
        "serie": request.form["serie"],
        "activo": request.form["activo"],
        "centro": request.form["centro"],
        "ubicacion": request.form["ubicacion"],
        "archivos": []
    }

    datos["equipos"].append(nuevo)

    guardar_inventario(datos)

    return redirect("/inventario")


# -------- VER EQUIPO --------

@app.route("/ver_equipo/<int:id>")
def ver_equipo(id):

    datos = cargar_inventario()

    if id >= len(datos["equipos"]):
        return "Equipo no encontrado"

    equipo = datos["equipos"][id]

    return render_template("ver_equipo.html", equipo=equipo)


# -------- SUBIR ARCHIVO --------

@app.route("/subir_archivo/<int:id>", methods=["POST"])
def subir_archivo(id):

    archivo = request.files["archivo"]

    if archivo:

        ruta = os.path.join(CARPETA_ARCHIVOS, archivo.filename)
        archivo.save(ruta)

        datos = cargar_inventario()

        if id < len(datos["equipos"]):
            datos["equipos"][id]["archivos"].append(archivo.filename)
            guardar_inventario(datos)

    return redirect(f"/ver_equipo/{id}")


# -------- DESCARGAR ARCHIVO --------

@app.route("/descargar/<nombre>")
def descargar(nombre):
    return send_from_directory(CARPETA_ARCHIVOS, nombre, as_attachment=True)


# -------- EDITAR EQUIPO --------

@app.route("/editar_equipo/<int:id>", methods=["GET", "POST"])
def editar_equipo(id):

    datos = cargar_inventario()

    if id >= len(datos["equipos"]):
        return "Equipo no encontrado"

    if request.method == "POST":

        datos["equipos"][id]["nombre"] = request.form["nombre"]
        datos["equipos"][id]["modelo"] = request.form["modelo"]
        datos["equipos"][id]["marca"] = request.form["marca"]
        datos["equipos"][id]["serie"] = request.form["serie"]
        datos["equipos"][id]["activo"] = request.form["activo"]
        datos["equipos"][id]["centro"] = request.form["centro"]
        datos["equipos"][id]["ubicacion"] = request.form["ubicacion"]

        guardar_inventario(datos)

        return redirect("/inventario")

    equipo = datos["equipos"][id]

    return render_template("editar_equipo.html", equipo=equipo)


# -------- CRONOGRAMA --------

@app.route("/cronograma")
def cronograma():
    return "Página de cronograma"


# -------- EJECUTAR --------

if __name__ == "__main__":
    app.run(debug=True)