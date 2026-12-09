# Crea un usuario administrador de respaldo por si se olvida la clave.
# El usuario y la clave se sacan del archivo .env
# Se ejecuta con: python crear_respaldo.py

import os
from datetime import date

from config.database import Database
from models.admin_rrhh import AdminRRHH
from models.empleado_dao import EmpleadoDAO
from models.usuario import Usuario

Database().init_db()

usuario = os.environ.get("RESPALDO_USUARIO")
clave = os.environ.get("RESPALDO_CLAVE")

if not usuario or not clave:
    print("Falta RESPALDO_USUARIO o RESPALDO_CLAVE en el archivo .env")
elif EmpleadoDAO.obtener_por_username(usuario):
    print("El usuario de respaldo ya existe.")
else:
    admin = AdminRRHH(
        nombre="Usuario Respaldo",
        direccion="Oficina central",
        telefono="+56900000000",
        correo="respaldo@ecotech.cl",
        fecha_inicio_contrato=date.today(),
        salario=1000000,
        usuario=Usuario(usuario, clave),
    )
    if EmpleadoDAO.crear(admin):
        print("Usuario de respaldo creado. La clave está en el archivo .env")
    else:
        print("No se pudo crear el usuario de respaldo.")
