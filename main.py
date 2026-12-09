import pymysql

from config.database import Database
from controllers.main_controller import MainController

def main() -> None:
    # 1. Inicializar la base de datos (crear tablas si no existen)
    print("Inicializando sistema...")
    try:
        db = Database()
        db.init_db()
    except (pymysql.Error, ValueError) as e:
        # Mensaje claro: no se muestra el detalle técnico ni las credenciales.
        print(Database.explicar_error(e))
        return

    # 2. Iniciar el controlador principal que maneja el flujo de la aplicación
    app = MainController()
    app.ejecutar()

if __name__ == "__main__":
    main()
