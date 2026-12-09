from views.utils import leer_numero, leer_fecha, confirmar
from models.proyecto import Proyecto


class ProyectoView:
    @staticmethod
    def mostrar_menu() -> int:
        print("\n" + "-"*30)
        print("   GESTIÓN DE PROYECTOS")
        print("-"*30)
        print("1.- Agregar proyecto")
        print("2.- Listar proyectos")
        print("3.- Ver empleados asignados a un proyecto")
        print("4.- Eliminar proyecto")
        print("0.- Volver al menú principal")
        print("-"*30)
        return leer_numero("Seleccione una opción: ")

    @staticmethod
    def formulario_nuevo_proyecto() -> dict:
        print("\n--- Agregar Nuevo Proyecto ---")
        return {
            "nombre": input("Nombre del proyecto: "),
            "descripcion": input("Descripción: "),
            "fecha_inicio": leer_fecha("Fecha de inicio"),
        }

    @staticmethod
    def solicitar_id() -> int:
        return leer_numero("Ingrese el ID del proyecto: ")

    @staticmethod
    def mostrar_lista_proyectos(proyectos: list[Proyecto]) -> None:
        print("\n--- Lista de Proyectos ---")
        if not proyectos:
            print("No hay proyectos registrados.")
        for p in proyectos:
            print(p)
        print("-" * 30)

    @staticmethod
    def mostrar_asignados(proyecto: Proyecto, asignados: list[dict]) -> None:
        print(f"\n--- Asignados a '{proyecto.nombre}' ---")
        if not asignados:
            print("Sin empleados asignados.")
        for a in asignados:
            print(f"{a['empleado']} | Rol: {a['rol']} | Desde: {a['fecha']:%d-%m-%Y}")
        print("-" * 30)

    @staticmethod
    def confirmar_eliminacion(nombre: str) -> bool:
        return confirmar(f"¿Está seguro que desea eliminar el proyecto '{nombre}'?")

    @staticmethod
    def mostrar_mensaje(mensaje: str) -> None:
        print(f"[PROYECTOS] {mensaje}")
