from config.database import Database, a_fecha
from models.asignacion import Asignacion


class AsignacionDAO:
    """Data Access Object para Asignacion (empleado <-> proyecto)."""

    @staticmethod
    def crear(asignacion: Asignacion) -> bool:
        conn = Database().get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO asignacion (id_empleado, id_proyecto, fecha_asignacion, rol) "
                "VALUES (%(emp)s, %(proy)s, %(fecha)s, %(rol)s)",
                {"emp": asignacion.empleado.id_empleado, "proy": asignacion.proyecto.id_proyecto,
                 "fecha": asignacion.fecha_asignacion, "rol": asignacion.rol}
            )
            asignacion.id_asignacion = cursor.lastrowid
            conn.commit()
            return True
        except Exception:
            print("Error al crear asignación en BD.")
            return False
        finally:
            conn.close()

    @staticmethod
    def existe(id_empleado: int, id_proyecto: int) -> bool:
        conn = Database().get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT COUNT(*) FROM asignacion WHERE id_empleado = %s AND id_proyecto = %s",
                [id_empleado, id_proyecto]
            )
            return int(cursor.fetchone()[0]) > 0
        except Exception:
            print("Error al consultar asignación.")
            return False
        finally:
            conn.close()

    @staticmethod
    def obtener_por_proyecto(id_proyecto: int) -> list[dict]:
        conn = Database().get_connection()
        resultado = []
        try:
            cursor = conn.cursor()
            cursor.execute(
                """SELECT e.nombre, a.rol, a.fecha_asignacion
                   FROM asignacion a JOIN empleado e ON e.id_empleado = a.id_empleado
                   WHERE a.id_proyecto = %s ORDER BY a.fecha_asignacion""",
                [id_proyecto]
            )
            for nombre, rol, fecha in cursor.fetchall():
                resultado.append({"empleado": nombre, "rol": rol, "fecha": a_fecha(fecha)})
        except Exception:
            print("Error al obtener asignaciones.")
        finally:
            conn.close()
        return resultado
