import os
from datetime import datetime

import pymysql
from dotenv import load_dotenv
from pymysql.connections import Connection

# Carga las variables del archivo .env (credenciales fuera del código).
load_dotenv()


def a_fecha(valor):
    """Por si el driver devuelve datetime; el dominio trabaja con date."""
    if isinstance(valor, datetime):
        return valor.date()
    return valor


class Database:
    """
    Clase que gestiona la conexión a la base de datos (MySQL en alwaysdata)
    implementando el patrón Singleton para evitar múltiples instancias innecesarias.
    """
    _instance = None

    _FIN = ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4"

    # Orden importa: las tablas con llaves foráneas van después de las referenciadas.
    _TABLAS = [
        ("departamento", """
            CREATE TABLE IF NOT EXISTS departamento (
                id_departamento INT AUTO_INCREMENT PRIMARY KEY,
                nombre VARCHAR(100) NOT NULL,
                piso SMALLINT NOT NULL
            """ + _FIN),
        ("proyecto", """
            CREATE TABLE IF NOT EXISTS proyecto (
                id_proyecto INT AUTO_INCREMENT PRIMARY KEY,
                nombre VARCHAR(100) NOT NULL,
                descripcion VARCHAR(400),
                fecha_inicio DATE NOT NULL
            """ + _FIN),
        # direccion, telefono y salario se guardan CIFRADOS (ServicioCifrado), por eso el tamaño.
        ("empleado", """
            CREATE TABLE IF NOT EXISTS empleado (
                id_empleado INT AUTO_INCREMENT PRIMARY KEY,
                tipo VARCHAR(12) NOT NULL,
                nombre VARCHAR(100) NOT NULL,
                direccion VARCHAR(1000) NOT NULL,
                telefono VARCHAR(1000) NOT NULL,
                correo VARCHAR(120) NOT NULL UNIQUE,
                fecha_inicio_contrato DATE NOT NULL,
                salario VARCHAR(1000) NOT NULL,
                nivel SMALLINT,
                id_departamento INT,
                id_depto_dirigido INT UNIQUE,
                CONSTRAINT ck_empleado_tipo CHECK (tipo IN ('GERENTE', 'ADMIN_RRHH')),
                CONSTRAINT fk_emp_depto FOREIGN KEY (id_departamento)
                    REFERENCES departamento(id_departamento) ON DELETE SET NULL,
                CONSTRAINT fk_emp_dirigido FOREIGN KEY (id_depto_dirigido)
                    REFERENCES departamento(id_departamento) ON DELETE SET NULL
            """ + _FIN),
        # Composición: si se elimina el empleado, se elimina su usuario.
        ("usuario", """
            CREATE TABLE IF NOT EXISTS usuario (
                id_empleado INT PRIMARY KEY,
                username VARCHAR(30) NOT NULL UNIQUE,
                password_hash VARCHAR(200) NOT NULL,
                CONSTRAINT fk_usuario_emp FOREIGN KEY (id_empleado)
                    REFERENCES empleado(id_empleado) ON DELETE CASCADE
            """ + _FIN),
        ("asignacion", """
            CREATE TABLE IF NOT EXISTS asignacion (
                id_asignacion INT AUTO_INCREMENT PRIMARY KEY,
                id_empleado INT NOT NULL,
                id_proyecto INT NOT NULL,
                fecha_asignacion DATE NOT NULL,
                rol VARCHAR(60) NOT NULL,
                CONSTRAINT uq_asignacion UNIQUE (id_empleado, id_proyecto),
                CONSTRAINT fk_asig_emp FOREIGN KEY (id_empleado)
                    REFERENCES empleado(id_empleado) ON DELETE CASCADE,
                CONSTRAINT fk_asig_proy FOREIGN KEY (id_proyecto)
                    REFERENCES proyecto(id_proyecto) ON DELETE CASCADE
            """ + _FIN),
        # Composición: los registros de tiempo mueren con el empleado.
        ("registro_tiempo", """
            CREATE TABLE IF NOT EXISTS registro_tiempo (
                id_registro INT AUTO_INCREMENT PRIMARY KEY,
                id_empleado INT NOT NULL,
                id_proyecto INT NOT NULL,
                fecha DATE NOT NULL,
                horas DECIMAL(4,2) NOT NULL,
                descripcion VARCHAR(200) NOT NULL,
                CONSTRAINT ck_horas CHECK (horas > 0 AND horas <= 24),
                CONSTRAINT fk_reg_emp FOREIGN KEY (id_empleado)
                    REFERENCES empleado(id_empleado) ON DELETE CASCADE,
                CONSTRAINT fk_reg_proy FOREIGN KEY (id_proyecto)
                    REFERENCES proyecto(id_proyecto) ON DELETE CASCADE
            """ + _FIN),
    ]

    _VARIABLES = ("DB_HOST", "DB_NAME", "DB_USER", "DB_PASSWORD")

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Database, cls).__new__(cls)
        return cls._instance

    @staticmethod
    def _leer(nombre: str) -> str:
        """Lee una variable del .env quitando espacios y comillas sobrantes."""
        return os.environ.get(nombre, "").strip().strip("\"'").strip()

    def variables_faltantes(self) -> list[str]:
        return [v for v in self._VARIABLES if not self._leer(v)]

    def get_connection(self) -> Connection:
        """
        Retorna una conexión a MySQL (alwaysdata).
        Las credenciales se leen del archivo .env, no están escritas en el código.
        """
        faltan = self.variables_faltantes()
        if faltan:
            raise ValueError("Faltan datos en el archivo .env: " + ", ".join(faltan))
        return pymysql.connect(
            host=self._leer("DB_HOST"),
            port=int(self._leer("DB_PORT") or "3306"),
            database=self._leer("DB_NAME"),
            user=self._leer("DB_USER"),
            password=self._leer("DB_PASSWORD"),
            charset="utf8mb4",
            connect_timeout=10,
        )

    @staticmethod
    def explicar_error(error: Exception) -> str:
        """Traduce el error de conexión a un mensaje claro (sin mostrar la contraseña)."""
        if isinstance(error, ValueError):
            return str(error)
        texto = str(error).lower()
        if "access denied for user" in texto:
            return "Usuario o contraseña incorrectos: revise DB_USER y DB_PASSWORD en el .env."
        if "unknown database" in texto:
            return "La base de datos no existe: revise DB_NAME (con el prefijo de la cuenta)."
        if "unknown mysql server host" in texto or "getaddrinfo" in texto or "11001" in texto:
            return "No se encontró el servidor: revise DB_HOST en el .env y su conexión a internet."
        if "timed out" in texto or "timeout" in texto or "can't connect" in texto:
            return "No se pudo llegar al servidor: revise DB_HOST, DB_PORT (3306) y su conexión a internet."
        if "denied" in texto and "database" in texto:
            return "El usuario no tiene permisos sobre la base: asígnele todos los permisos en alwaysdata."
        return "No se pudo conectar a la base de datos. Revise los datos del archivo .env."

    def init_db(self) -> None:
        """
        Crea las tablas necesarias si no existen (CREATE TABLE IF NOT EXISTS).
        """
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            for nombre, ddl in self._TABLAS:
                try:
                    cursor.execute(ddl)
                except pymysql.Error:
                    print(f"Error al crear la tabla {nombre}.")
                    raise
            conn.commit()
        finally:
            conn.close()


if __name__ == "__main__":
    db = Database()
    db.init_db()
    print("Base de datos inicializada correctamente.")
