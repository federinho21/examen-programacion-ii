import os
from datetime import datetime, timezone
from uuid import uuid4

from flask import Flask, jsonify, request
from pymongo import ASCENDING, DESCENDING, MongoClient
from pymongo.errors import PyMongoError


def token():
    return uuid4().hex


def fecha_actual():
    return datetime.now(timezone.utc)


def datos_requeridos(*campos):
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        return None
    if any(not isinstance(datos.get(campo), str) or not datos[campo].strip()
           for campo in campos):
        return None
    return {campo: datos[campo].strip() for campo in campos}


def serializar_articulo(articulo):
    # MongoDB puede devolver fechas UTC sin información de zona horaria.
    for registro in [articulo, *articulo["Comentarios"]]:
        fecha = registro["Fecha"]
        if fecha.tzinfo is None:
            fecha = fecha.replace(tzinfo=timezone.utc)
        registro["Fecha"] = fecha.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
    return articulo


def crear_app(articulos=None):
    app = Flask(__name__)
    nombre_base = os.environ.get("MONGO_DB", "examen_articulos")
    if articulos is None:
        cliente = MongoClient(
            os.environ.get("MONGO_URI", "mongodb://localhost:27017"),
            serverSelectionTimeoutMS=3000,
        )
        articulos = cliente[nombre_base].articulos

    @app.errorhandler(PyMongoError)
    def error_mongodb(error):
        app.logger.error("Error de MongoDB (%s)", type(error).__name__)
        return jsonify(error="MongoDB no está disponible o rechazó la operación."), 503

    @app.get("/acerca-de")
    def acerca_de():
        nombres = os.environ.get("INTEGRANTES", "Federick Ismael Umaña Gutierrez")
        integrantes = [nombre.strip() for nombre in nombres.split(",") if nombre.strip()]
        return jsonify(
            proyecto="API de artículos",
            curso="ITI-321 – Programación II",
            descripcion="API REST para administrar artículos y comentarios.",
            desarrollada_por=", ".join(integrantes),
            integrantes=integrantes,
            version="1.0.0",
            lenguaje="Python",
            framework="Flask",
            base_de_datos={"motor": "MongoDB", "nombre": nombre_base, "coleccion": "articulos"},
        )

    @app.post("/articulos")
    def agregar_articulo():
        articulo = datos_requeridos("Titulo", "Descripcion", "Cuerpo", "Autor")
        if articulo is None:
            return jsonify(error="Titulo, Descripcion, Cuerpo y Autor requieren texto."), 400
        articulo.update(_id=token(), Fecha=fecha_actual(), Comentarios=[])
        articulos.insert_one(articulo)
        return (
            jsonify(serializar_articulo(articulo)),
            201,
            {"Location": f"/articulos/{articulo['_id']}"},
        )

    @app.get("/articulos")
    def listar_articulos():
        documentos = articulos.find().sort([("Fecha", DESCENDING), ("_id", ASCENDING)])
        return jsonify([serializar_articulo(documento) for documento in documentos])

    @app.get("/articulos/<id_articulo>")
    def consultar_articulo(id_articulo):
        articulo = articulos.find_one({"_id": id_articulo})
        if articulo is None:
            return jsonify(error="Artículo no encontrado."), 404
        return jsonify(serializar_articulo(articulo))

    @app.patch("/articulos/<id_articulo>")
    def modificar_cuerpo(id_articulo):
        datos = datos_requeridos("Cuerpo")
        if datos is None or set(request.get_json()) != {"Cuerpo"}:
            return jsonify(error="Envíe únicamente Cuerpo como texto no vacío."), 400
        resultado = articulos.update_one({"_id": id_articulo}, {"$set": datos})
        if not resultado.matched_count:
            return jsonify(error="Artículo no encontrado."), 404
        return "", 204

    @app.delete("/articulos/<id_articulo>")
    def borrar_articulo(id_articulo):
        resultado = articulos.delete_one({"_id": id_articulo})
        if not resultado.deleted_count:
            return jsonify(error="Artículo no encontrado."), 404
        return "", 204

    @app.post("/articulos/<id_articulo>/comentarios")
    def agregar_comentario(id_articulo):
        comentario = datos_requeridos("Comentario", "Autor")
        if comentario is None:
            return jsonify(error="Comentario y Autor requieren texto."), 400
        articulo = articulos.find_one({"_id": id_articulo}, {"Autor": 1})
        if articulo is None:
            return jsonify(error="Artículo no encontrado."), 404
        if articulo["Autor"].strip().casefold() == comentario["Autor"].casefold():
            return jsonify(error="El autor del artículo no puede comentarlo."), 400
        comentario["Fecha"] = fecha_actual()
        resultado = articulos.update_one(
            {"_id": id_articulo}, {"$push": {"Comentarios": comentario}}
        )
        if not resultado.matched_count:
            return jsonify(error="Artículo no encontrado."), 404
        comentario["Fecha"] = comentario["Fecha"].isoformat().replace("+00:00", "Z")
        return jsonify(comentario), 201

    return app
