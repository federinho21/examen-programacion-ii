# API de artículos

Tercera prueba parcial de ITI-321, Programación II. La API está hecha con Python, Flask y MongoDB.

## Rúbrica

| Parte | Puntos | Implementación |
| --- | ---: | --- |
| 1. Adecuación del proyecto | 10 | Configuración de MongoDB, función `token()`, fechas UTC y `GET /acerca-de`. Se usó una implementación propia porque la guía del profesor no estaba disponible. |
| 2. Crear artículo | 10 | `POST /articulos` valida los campos y guarda el artículo con una lista de comentarios vacía. |
| 3. Modificar artículo | 10 | `PATCH /articulos/{id}` recibe únicamente `Cuerpo`. |
| 4. Eliminar artículo | 10 | `DELETE /articulos/{id}` elimina el artículo y sus comentarios. |
| 5a. Listar todos | 10 | `GET /articulos` ordena por fecha descendente. |
| 5b. Consultar uno | 10 | `GET /articulos/{id}` busca por el identificador generado al crear. |
| 6. Agregar comentario | 10 | `POST /articulos/{id}/comentarios` agrega un comentario de otro autor. |
| Total | 70 | |

## Ejecutar en PowerShell

Con MongoDB iniciado, instalar las dependencias y ejecutar la API. La ruta `/acerca-de` incluye el nombre del estudiante. Si se necesita cambiar la lista de integrantes, se puede configurar `INTEGRANTES` con los nombres separados por comas.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:MONGO_URI = 'mongodb://localhost:27017'
.\.venv\Scripts\python.exe -m flask --app 'app:crear_app' run
```

La base de datos predeterminada es `examen_articulos` y la colección es `articulos`. La variable opcional `MONGO_DB` permite cambiar la base.

La API genera los identificadores con UUID4. Genera también las fechas en UTC al guardar cada artículo o comentario. MongoDB las guarda como fechas y la API las devuelve en formato ISO 8601. La validación del autor del comentario compara nombres sin distinguir mayúsculas y minúsculas.

## Demostración en Postman

Importar `Articulos.postman_collection.json` y ejecutar la colección en orden. Se crean dos artículos de demostración, se comprueba el orden y se guarda su identificador para probar la consulta, edición, comentarios y eliminación. La colección usa `http://127.0.0.1:5000` y elimina los artículos de demostración en la última carpeta.

## Entrega en GitHub

El enunciado pide al menos tres actualizaciones en GitHub y acceso de descarga para el profesor. Los cambios se pueden agrupar en configuración y creación, consultas y edición, y finalmente comentarios y demostración.
