from config.database import Database, a_fecha
from models.proyecto import Proyecto


class ProyectoDAO:
    """Data Access Object para la entidad Proyecto (MySQL)."""

    @staticmethod
    def _desde_fila(fila) -> Proyecto:
        return Proyecto(fila[1], fila[2] or "", a_fecha(fila[3]), int(fila[0]))

    @staticmethod
    def crear(proyecto: Proyecto) -> bool:
        conn = Database().get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO proyecto (nombre, descripcion, fecha_inicio) "
                "VALUES (%(nombre)s, %(descripcion)s, %(fecha)s)",
                {"nombre": proyecto.nombre, "descripcion": proyecto.descripcion,
                 "fecha": proyecto.fecha_inicio}
            )
            proyecto.id_proyecto = cursor.lastrowid
            conn.commit()
            return True
        except Exception:
            print("Error al crear proyecto en BD.")
            return False
        finally:
            conn.close()

    @staticmethod
    def obtener_todos() -> list[Proyecto]:
        conn = Database().get_connection()
        proyectos = []
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT id_proyecto, nombre, descripcion, fecha_inicio FROM proyecto ORDER BY id_proyecto")
            proyectos = [ProyectoDAO._desde_fila(f) for f in cursor.fetchall()]
        except Exception:
            print("Error al obtener proyectos.")
        finally:
            conn.close()
        return proyectos

    @staticmethod
    def obtener_por_id(id_proyecto: int) -> Proyecto | None:
        conn = Database().get_connection()
        proyecto = None
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id_proyecto, nombre, descripcion, fecha_inicio FROM proyecto WHERE id_proyecto = %s",
                [id_proyecto]
            )
            fila = cursor.fetchone()
            if fila:
                proyecto = ProyectoDAO._desde_fila(fila)
        except Exception:
            print("Error al obtener el proyecto.")
        finally:
            conn.close()
        return proyecto

    @staticmethod
    def eliminar(id_proyecto: int) -> bool:
        conn = Database().get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM proyecto WHERE id_proyecto = %s", [id_proyecto])
            conn.commit()
            return cursor.rowcount > 0
        except Exception:
            print("Error al eliminar proyecto.")
            return False
        finally:
            conn.close()
