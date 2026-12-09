from views.main_view import MainView
from controllers.departamento_controller import DepartamentoController
from controllers.empleado_controller import EmpleadoController
from controllers.proyecto_controller import ProyectoController
from controllers.servicios_externos_controller import ServiciosExternosController

class MainController:
    def __init__(self):
        self.view = MainView()
        self.departamento_controller = DepartamentoController()
        self.empleado_controller = EmpleadoController()
        self.proyecto_controller = ProyectoController()

    def ejecutar(self) -> None:
        # Primero hay que iniciar sesión: sin login no se puede usar ningún menú.
        try:
            if not self.empleado_controller.iniciar_sesion():
                self.view.mostrar_mensaje("No se pudo iniciar sesión. El sistema se cerrará.")
                return
        except Exception:
            self.view.mostrar_mensaje("Ocurrió un error al iniciar sesión. El sistema se cerrará.")
            return

        while True:
            opcion = self.view.mostrar_menu()
            try:
                if opcion == 1:
                    self.departamento_controller.ejecutar()
                elif opcion == 2:
                    self.empleado_controller.ejecutar()
                elif opcion == 3:
                    self.proyecto_controller.ejecutar()
                elif opcion == 4:
                    empleado = self.empleado_controller.actual
                    ServiciosExternosController(empleado).ejecutar()
                elif opcion == 0:
                    self.empleado_controller.actual = None
                    self.view.mostrar_mensaje("Sesión cerrada. Gracias por usar el sistema de EcoTech. ¡Hasta luego!")
                    break
                else:
                    self.view.mostrar_mensaje("Opción no válida. Por favor, intente nuevamente.")
            except Exception:
                # Cualquier error no previsto (ej: base de datos caída) vuelve al menú
                # en vez de cerrar el programa, y no se muestra el detalle técnico.
                self.view.mostrar_mensaje("Ocurrió un error inesperado. Intente nuevamente.")
