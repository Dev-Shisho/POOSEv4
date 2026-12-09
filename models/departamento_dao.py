from config.database import Database
from models.departamento import Departamento


class DepartamentoDAO:
    """
    Data Access Object para la entidad Departamento (MySQL).
    Maneja las operaciones CRUD en la base de datos.
    """

    @staticmethod
    def crear(departamento: Departamento) -> bool:
        conn = Database().get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO departamento (nombre, piso) VALUES (%(nombre)s, %(piso)s)",
                {"nombre": departamento.nombre, "piso": departamento.piso}
            )
            departamento.id_departamento = cursor.lastrowid
            conn.commit()
            return True
        except Exception:
            print("Error al crear departamento en BD.")
            return False
        finally:
            conn.close()

    @staticmethod
    def obtener_todos() -> list[Departamento]:
        conn = Database().get_connection()
        departamentos = []
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT id_departamento, nombre, piso FROM departamento ORDER BY id_departamento")
            for fila in cursor.fetchall():
                departamentos.append(Departamento(fila[1], int(fila[2]), int(fila[0])))
        except Exception:
            print("Error al obtener departamentos.")
        finally:
            conn.close()
        return departamentos

    @staticmethod
    def obtener_por_id(id_departamento: int) -> Departamento | None:
        conn = Database().get_connection()
        departamento = None
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id_departamento, nombre, piso FROM departamento WHERE id_departamento = %s",
                [id_departamento]
            )
            fila = cursor.fetchone()
            if fila:
                departamento = Departamento(fila[1], int(fila[2]), int(fila[0]))
        except Exception:
            print("Error al obtener el departamento.")
        finally:
            conn.close()
        return departamento

    @staticmethod
    def actualizar(departamento: Departamento) -> bool:
        if departamento.id_departamento is None:
            return False
        conn = Database().get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE departamento SET nombre = %s, piso = %s WHERE id_departamento = %s",
                [departamento.nombre, departamento.piso, departamento.id_departamento]
            )
            conn.commit()
            return cursor.rowcount > 0
        except Exception:
            print("Error al actualizar departamento.")
            return False
        finally:
            conn.close()

    @staticmethod
    def eliminar(id_departamento: int) -> bool:
        conn = Database().get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM departamento WHERE id_departamento = %s", [id_departamento])
            conn.commit()
            return cursor.rowcount > 0
        except Exception:
            print("Error al eliminar departamento.")
            return False
        finally:
            conn.close()
