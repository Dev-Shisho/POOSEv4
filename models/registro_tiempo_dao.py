from config.database import Database
from models.registro_tiempo import RegistroTiempo


class RegistroTiempoDAO:
    """Data Access Object para RegistroTiempo."""

    @staticmethod
    def crear(registro: RegistroTiempo) -> bool:
        conn = Database().get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO registro_tiempo (id_empleado, id_proyecto, fecha, horas, descripcion) "
                "VALUES (%(emp)s, %(proy)s, %(fecha)s, %(horas)s, %(descripcion)s)",
                {"emp": registro.empleado.id_empleado, "proy": registro.proyecto.id_proyecto,
                 "fecha": registro.fecha, "horas": registro.horas,
                 "descripcion": registro.descripcion}
            )
            registro.id_registro = cursor.lastrowid
            conn.commit()
            return True
        except Exception:
            print("Error al guardar registro de tiempo.")
            return False
        finally:
            conn.close()

    @staticmethod
    def total_horas(id_empleado: int) -> float:
        conn = Database().get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT COALESCE(SUM(horas), 0) FROM registro_tiempo WHERE id_empleado = %s", [id_empleado]
            )
            return float(cursor.fetchone()[0])
        except Exception:
            print("Error al sumar horas.")
            return 0.0
        finally:
            conn.close()
