from views.utils import leer_numero

class MainView:
    @staticmethod
    def mostrar_menu() -> int:
        print("\n" + "="*30)
        print("    ECOTECH - MENÚ PRINCIPAL")
        print("="*30)
        print("1.- Gestión de Departamentos")
        print("2.- Recursos Humanos (empleados)")
        print("3.- Gestión de Proyectos")
        print("4.- Servicios externos (clima y tipo de cambio)")
        print("0.- Cerrar sesión y salir")
        print("="*30)
        return leer_numero("Seleccione una opción: ")

    @staticmethod
    def mostrar_mensaje(mensaje: str) -> None:
        print(f"\n[SISTEMA] {mensaje}")
