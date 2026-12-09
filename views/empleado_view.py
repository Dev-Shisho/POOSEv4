from views.utils import leer_numero, leer_decimal, leer_fecha, leer_password, confirmar
from models.admin_rrhh import AdminRRHH
from models.departamento import Departamento
from models.empleado import Empleado
from models.gerente import Gerente
from models.proyecto import Proyecto


class EmpleadoView:
    @staticmethod
    def mostrar_menu(empleado: Empleado) -> int:
        print("\n" + "-"*40)
        print(f" RECURSOS HUMANOS - {empleado.nombre} ({empleado.CARGO})")
        print("-"*40)
        print("1.- Registrar horas trabajadas")
        print("2.- Ver mi perfil y bono")
        print("3.- Actualizar mis datos de contacto")
        print("4.- Listar empleados")
        print("5.- Generar informe (PDF / Excel)")
        if isinstance(empleado, AdminRRHH):
            print("6.- Registrar empleado")
            print("7.- Asignar empleado a departamento")
            print("8.- Reasignar empleado de departamento")
            print("9.- Eliminar empleado")
        if isinstance(empleado, Gerente):
            print("10.- Aprobar asignación a proyecto")
        print("0.- Volver al menú principal")
        print("-"*40)
        return leer_numero("Seleccione una opción: ")

    @staticmethod
    def formulario_login() -> tuple[str, str]:
        print("\n--- Iniciar sesión ---")
        username = input("Usuario: ").strip()
        password = leer_password("Contraseña: ")
        return username, password

    @staticmethod
    def formulario_nuevo_empleado(departamentos: list[Departamento], solo_admin: bool = False) -> dict:
        print("\n--- Registrar Nuevo Empleado ---")
        if solo_admin:
            tipo = 2
        else:
            print("Cargo: 1.- Gerente, 2.- Administrador RRHH")
            tipo = leer_numero("Seleccione un cargo (1-2): ")
        datos = {
            "tipo": tipo,
            "nombre": input("Nombre completo: "),
            "direccion": input("Dirección: "),
            "telefono": input("Teléfono (ej: +56912345678): "),
            "correo": input("Correo electrónico: "),
            "fecha_inicio_contrato": leer_fecha("Fecha de inicio de contrato"),
            "salario": leer_decimal("Salario mensual: "),
            "username": input("Nombre de usuario (4-30 caracteres): ").strip(),
            "password": leer_password("Contraseña (mínimo 8 caracteres): ", repetir=True),
            "nivel": 1,
            "id_departamento": None,
            "id_depto_dirigido": None,
        }
        if tipo == 1:
            datos["nivel"] = leer_numero("Nivel de gerencia (1-5): ")
        if departamentos and not solo_admin:
            EmpleadoView.mostrar_departamentos(departamentos)
            op = leer_numero("ID del departamento al que pertenece (0 para ninguno): ")
            datos["id_departamento"] = op if op > 0 else None
            if tipo == 1:
                op = leer_numero("ID del departamento que dirige (0 para ninguno): ")
                datos["id_depto_dirigido"] = op if op > 0 else None
        return datos

    @staticmethod
    def mostrar_departamentos(departamentos: list[Departamento]) -> None:
        print("\nDepartamentos disponibles:")
        if not departamentos:
            print("No hay departamentos registrados.")
        for d in departamentos:
            print(f"{d.id_departamento}.- {d.nombre} (Piso {d.piso})")

    @staticmethod
    def solicitar_id_empleado() -> int:
        return leer_numero("Ingrese el ID del empleado: ")

    @staticmethod
    def solicitar_id_departamento(departamentos: list[Departamento]) -> int:
        EmpleadoView.mostrar_departamentos(departamentos)
        return leer_numero("Seleccione el ID del departamento: ")

    @staticmethod
    def formulario_horas(proyectos: list[Proyecto]) -> dict:
        print("\n--- Registrar Horas ---")
        for p in proyectos:
            print(f"{p.id_proyecto}.- {p.nombre}")
        return {
            "id_proyecto": leer_numero("ID del proyecto: "),
            "fecha": leer_fecha("Fecha trabajada"),
            "horas": leer_decimal("Horas trabajadas: "),
            "descripcion": input("Descripción del trabajo: "),
        }

    @staticmethod
    def formulario_contacto(empleado: Empleado) -> dict:
        print("\n--- Actualizar Contacto (deje en blanco para mantener) ---")
        direccion = input(f"Dirección actual ({empleado.direccion}): ").strip() or empleado.direccion
        telefono = input(f"Teléfono actual ({empleado.telefono}): ").strip() or empleado.telefono
        correo = input(f"Correo actual ({empleado.correo}): ").strip() or empleado.correo
        return {"direccion": direccion, "telefono": telefono, "correo": correo}

    @staticmethod
    def formulario_asignacion(proyectos: list[Proyecto]) -> dict:
        print("\n--- Asignar empleado a proyecto ---")
        for p in proyectos:
            print(f"{p.id_proyecto}.- {p.nombre}")
        return {
            "id_empleado": leer_numero("ID del empleado: "),
            "id_proyecto": leer_numero("ID del proyecto: "),
            "rol": input("Rol en el proyecto: "),
        }

    @staticmethod
    def solicitar_formato_informe() -> int:
        print("Formato: 1.- PDF, 2.- Excel, 0.- Cancelar")
        return leer_numero("Seleccione: ")

    @staticmethod
    def mostrar_perfil(empleado: Empleado, bono: float, horas: float) -> None:
        print("\n--- Mi Perfil ---")
        print(empleado)
        print(f"Dirección: {empleado.direccion} | Teléfono: {empleado.telefono}")
        print(f"Inicio de contrato: {empleado.fecha_inicio_contrato:%d-%m-%Y}")
        print(f"Salario: ${empleado.salario:,.0f} | Bono estimado: ${bono:,.0f}")
        print(f"Horas registradas en total: {horas:.2f}")
        print("-" * 40)

    @staticmethod
    def mostrar_lista_empleados(empleados: list[Empleado]) -> None:
        print("\n--- Lista de Empleados ---")
        if not empleados:
            print("No hay empleados registrados.")
        for e in empleados:
            print(e)
        print("-" * 40)

    @staticmethod
    def confirmar_eliminacion(nombre: str) -> bool:
        return confirmar(f"¿Está seguro que desea eliminar al empleado {nombre}?")

    @staticmethod
    def mostrar_mensaje(mensaje: str) -> None:
        print(f"[RRHH] {mensaje}")
