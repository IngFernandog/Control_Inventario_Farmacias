"""Punto de entrada principal para el servidor web de Control de Inventario de Farmacias.

Inicializa la conexión con MySQL Server 8.0, instancia el gestor de inventario
con los TADs en memoria, carga automáticamente los datos iniciales y registra las rutas HTTP de Flask.
"""

from flask import Flask
from src.persistencia import PersistenciaMySQL
from src.gestor import GestorInventario
from src.rutas import registrar_rutas
from src.datos import DatosIniciales  # <- Importado para la carga automática de datos


def crear_app() -> Flask:
    """Fábrica de la aplicación Flask (Application Factory pattern).
    Configura la persistencia, el gestor, carga datos iniciales y registra las rutas web.
    """
    app = Flask(__name__, template_folder="templates", static_folder="static")

    # 1. Configuración de la persistencia MySQL
    repo = PersistenciaMySQL(
        host="127.0.0.1",
        usuario="root",
        password="admin1",
        puerto=3306,
        base_datos="control_inventario_farmacias"
    )

    # 2. Inicializar el gestor de inventario y cargar datos iniciales automáticamente
    try:
        gestor = GestorInventario(repo)
        
        # Carga automática de los archivos de datos (CSV) al arrancar el servidor
        try:
            datos_iniciales = DatosIniciales.desde_carpeta("datos")
            repo.importar_datos(datos_iniciales)
            print("[INFO] Datos iniciales cargados automáticamente con éxito.")
        except Exception as ex:
            print(f"[AVISO] Los datos ya estaban cargados o la carpeta no requirió importación: {ex}")

        print("[INFO] Gestor de inventario inicializado correctamente con MySQL.")
    except Exception as e:
        print(f"[ERROR] No se pudo conectar a MySQL o cargar el estado: {e}")
        print("[AVISO] Asegúrate de haber ejecutado 'sql/esquema.sql' en MySQL Workbench.")
        raise

    # 3. Registrar las rutas y blueprints de la API web
    registrar_rutas(app, gestor)

    return app


def main() -> int:
    app = crear_app()
    print("[INFO] Iniciando servidor web Flask en http://127.0.0.1:5000")
    # Ejecuta el servidor en modo desarrollo
    app.run(host="127.0.0.1", port=5000, debug=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())