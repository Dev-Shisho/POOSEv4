import pymysql

from config.database import Database, a_fecha
from models.admin_rrhh import AdminRRHH
from models.departamento import Departamento
from models.empleado import Empleado
from models.gerente import Gerente
from models.usuario import Usuario
from services.servicio_cifrado import ServicioCifrado


class EmpleadoDAO:
    """
    Data Access Object para Empleado (Gerente / AdminRRHH) y su Usuario.
    direccion, telefono y salario se guardan cifrados.
    """
    _SELECT = """
        SELECT e.id_empleado, e.tipo, e.nombre, e.direccion, e.telefono, e.correo,
               e.fecha_inicio_contrato, e.salario, e.nivel, e.id_departamento,
               e.id_depto_dirigido, u.username, u.password_hash
        FROM empleado e
        LEFT JOIN usuario u ON u.id_empleado = e.id_empleado
    """

    @staticmethod
    def _departamento(cursor, id_departamento) -> Departamento | None:
        if id_departamento is None:
            return None
        cursor.execute(
            "SELECT id_departamento, nombre, piso FROM departamento WHERE id_departamento = %s",
            [id_departamento]
        )
        fila = cursor.fetchone()
        return Departamento(fila[1], int(fila[2]), int(fila[0])) if fila else None

    @staticmethod
    def _construir(cursor, fila) -> Empleado:
        (id_emp, tipo, nombre, dir_cif, tel_cif, correo, fecha, sal_cif,
         nivel, id_depto, id_dirigido, username, pwd_hash) = fila
        cifrado = ServicioCifrado()
        datos = dict(
            nombre=nombre,
            direccion=cifrado.descifrar(dir_cif),
            telefono=cifrado.descifrar(tel_cif),
            correo=correo,
            fecha_inicio_contrato=a_fecha(fecha),
            salario=float(cifrado.descifrar(sal_cif)),
            id_empleado=int(id_emp),
            departamento=EmpleadoDAO._departamento(cursor, id_depto),
            usuario=Usuario(username, password_hash=pwd_hash) if username else None,
        )
        if tipo == Gerente.TIPO:
            gerente = Gerente(nivel=int(nivel or 1), **datos)
            gerente.departamento_dirigido = EmpleadoDAO._departamento(cursor, id_dirigido)
            return gerente
        return AdminRRHH(**datos)

    @staticmethod
    def crear(empleado: Empleado) -> bool:
        conn = Database().get_connection()
        try:
            cursor = conn.cursor()
            cif = empleado.datos_cifrados(ServicioCifrado())
            dirigido = getattr(empleado, "departamento_dirigido", None)
            cursor.execute(
                """INSERT INTO empleado (tipo, nombre, direccion, telefono, correo,
                       fecha_inicio_contrato, salario, nivel, id_departamento, id_depto_dirigido)
                   VALUES (%(tipo)s, %(nombre)s, %(direccion)s, %(telefono)s, %(correo)s,
                       %(fecha)s, %(salario)s, %(nivel)s, %(id_dep)s, %(id_dir)s)""",
                {
                    "tipo": empleado.TIPO, "nombre": empleado.nombre,
                    "direccion": cif["direccion"], "telefono": cif["telefono"],
                    "correo": empleado.correo, "fecha": empleado.fecha_inicio_contrato,
                    "salario": cif["salario"], "nivel": getattr(empleado, "nivel", None),
                    "id_dep": empleado.departamento.id_departamento if empleado.departamento else None,
                    "id_dir": dirigido.id_departamento if dirigido else None,
                }
            )
            empleado.id_empleado = cursor.lastrowid
            if empleado.usuario:
                cursor.execute(
                    "INSERT INTO usuario (id_empleado, username, password_hash) VALUES (%s, %s, %s)",
                    [empleado.id_empleado, empleado.usuario.username, empleado.usuario.password_hash]
                )
            conn.commit()
            return True
        except pymysql.IntegrityError:
            conn.rollback()
            empleado.id_empleado = None
            print("Error de integridad (correo o usuario repetido, o departamento ya dirigido).")
            return False
        except Exception:
            conn.rollback()
            empleado.id_empleado = None
            print("Error al crear empleado en BD.")
            return False
        finally:
            conn.close()

    @staticmethod
    def _consultar(where: str = "", parametros: list | None = None, uno: bool = False):
        conn = Database().get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(EmpleadoDAO._SELECT + where, parametros or [])
            filas = [cursor.fetchone()] if uno else cursor.fetchall()
            empleados = [EmpleadoDAO._construir(cursor, f) for f in filas if f]
            return (empleados[0] if empleados else None) if uno else empleados
        except Exception:
            print("Error al consultar empleados.")
            return None if uno else []
        finally:
            conn.close()

    @staticmethod
    def obtener_todos() -> list[Empleado]:
        return EmpleadoDAO._consultar(" ORDER BY e.id_empleado")

    @staticmethod
    def obtener_por_id(id_empleado: int) -> Empleado | None:
        return EmpleadoDAO._consultar(" WHERE e.id_empleado = %s", [id_empleado], uno=True)

    @staticmethod
    def obtener_por_username(username: str) -> Empleado | None:
        return EmpleadoDAO._consultar(" WHERE u.username = %s", [username.strip().lower()], uno=True)

    @staticmethod
    def contar() -> int:
        conn = Database().get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM empleado")
            return int(cursor.fetchone()[0])
        except Exception:
            print("Error al contar empleados.")
            return 0
        finally:
            conn.close()

    @staticmethod
    def actualizar(empleado: Empleado) -> bool:
        conn = Database().get_connection()
        try:
            cursor = conn.cursor()
            cif = empleado.datos_cifrados(ServicioCifrado())
            dirigido = getattr(empleado, "departamento_dirigido", None)
            cursor.execute(
                """UPDATE empleado SET nombre = %(nombre)s, direccion = %(direccion)s, telefono = %(telefono)s,
                       correo = %(correo)s, salario = %(salario)s, nivel = %(nivel)s,
                       id_departamento = %(id_dep)s, id_depto_dirigido = %(id_dir)s
                   WHERE id_empleado = %(id_emp)s""",
                {
                    "nombre": empleado.nombre, "direccion": cif["direccion"], "telefono": cif["telefono"],
                    "correo": empleado.correo, "salario": cif["salario"],
                    "nivel": getattr(empleado, "nivel", None),
                    "id_dep": empleado.departamento.id_departamento if empleado.departamento else None,
                    "id_dir": dirigido.id_departamento if dirigido else None,
                    "id_emp": empleado.id_empleado,
                }
            )
            conn.commit()
            return cursor.rowcount > 0
        except Exception:
            conn.rollback()
            print("Error al actualizar empleado.")
            return False
        finally:
            conn.close()

    @staticmethod
    def eliminar(id_empleado: int) -> bool:
        conn = Database().get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM empleado WHERE id_empleado = %s", [id_empleado])
            conn.commit()
            return cursor.rowcount > 0
        except Exception:
            print("Error al eliminar empleado.")
            return False
        finally:
            conn.close()
