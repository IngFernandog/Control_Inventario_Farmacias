"""Punto de entrada principal para el servidor web de Control de Inventario de Farmacias.

Inicializa la conexión con MySQL Server 8.0, instancia el gestor de inventario
con los TADs en memoria, carga automáticamente los datos iniciales y registra las rutas HTTP de Flask.
"""

import os
from getpass import getpass

from flask import Flask
from src.persistencia import PersistenciaMySQL
from src.gestor import GestorInventario
from src.rutas import registrar_rutas
from src.datos import leer_datos


def crear_app() -> Flask:
    """Fábrica de la aplicación Flask (Application Factory pattern).
    Configura la persistencia, el gestor, carga datos iniciales y registra las rutas web.
    """
    app = Flask(__name__, template_folder="templates", static_folder="static")

    # 1. Configuración de la persistencia MySQL
    usuario = os.getenv("FARMACIAS_DB_USER", "root")
    clave = os.getenv("FARMACIAS_DB_PASSWORD")
    if clave is None:
        clave = getpass(f"Contraseña de MySQL para {usuario}: ")
    repo = PersistenciaMySQL(
        host="127.0.0.1",
        usuario=usuario,
        password=clave,
        puerto=3306,
        base_datos="control_inventario_farmacias"
    )

    # 2. Inicializar el gestor de inventario y cargar datos iniciales automáticamente
    try:
        gestor = GestorInventario(repo)
        
        # Carga automática de los archivos de datos (CSV) al arrancar el servidor
        try:
            datos_iniciales = leer_datos("datos")
            gestor.importar_datos(datos_iniciales)
            print("[INFO] Datos iniciales cargados automáticamente con éxito.")
        except Exception as ex:
            print(f"[AVISO] Los datos ya estaban cargados o la carpeta no requirió importación: {ex}")

        print("[INFO] Gestor de inventario inicializado correctamente con MySQL.")
    except Exception as e:
        print(f"[ERROR] No se pudo conectar a MySQL o cargar el estado: {e}")
        raise

    # 3. Registrar las rutas y blueprints de la API web
    registrar_rutas(app, gestor)

    return app


def main() -> int:
    app = crear_app()
    print("[INFO] Iniciando servidor web Flask en http://127.0.0.1:5000")
    # Ejecuta el servidor en modo desarrollo
    app.run(host="127.0.0.1", port=5000, debug=True, use_reloader=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())