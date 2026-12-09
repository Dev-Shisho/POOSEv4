from models.proyecto import Proyecto
from models.proyecto_dao import ProyectoDAO
from models.asignacion_dao import AsignacionDAO
from views.proyecto_view import ProyectoView


class ProyectoController:
    def __init__(self):
        self.view = ProyectoView()

    def ejecutar(self) -> None:
        while True:
            opcion = self.view.mostrar_menu()
            if opcion == 1:
                self.agregar_proyecto()
            elif opcion == 2:
                self.view.mostrar_lista_proyectos(ProyectoDAO.obtener_todos())
            elif opcion == 3:
                self.ver_asignados()
            elif opcion == 4:
                self.eliminar_proyecto()
            elif opcion == 0:
                self.view.mostrar_mensaje("Saliendo de la gestión de proyectos.")
                break
            else:
                self.view.mostrar_mensaje("Opción no válida.")

    def agregar_proyecto(self) -> None:
        datos = self.view.formulario_nuevo_proyecto()
        try:
            proyecto = Proyecto(datos['nombre'], datos['descripcion'], datos['fecha_inicio'])
            if ProyectoDAO.crear(proyecto):
                self.view.mostrar_mensaje(f"Proyecto agregado exitosamente con ID {proyecto.id_proyecto}.")
            else:
                self.view.mostrar_mensaje("Error al guardar en la base de datos.")
        except (ValueError, TypeError) as e:
            self.view.mostrar_mensaje(f"Error en los datos ingresados: {e}")

    def ver_asignados(self) -> None:
        proyecto = ProyectoDAO.obtener_por_id(self.view.solicitar_id())
        if not proyecto:
            self.view.mostrar_mensaje("Proyecto no encontrado.")
            return
        self.view.mostrar_asignados(proyecto, AsignacionDAO.obtener_por_proyecto(proyecto.id_proyecto))

    def eliminar_proyecto(self) -> None:
        proyecto = ProyectoDAO.obtener_por_id(self.view.solicitar_id())
        if not proyecto:
            self.view.mostrar_mensaje("Proyecto no encontrado.")
            return
        if self.view.confirmar_eliminacion(proyecto.nombre):
            if ProyectoDAO.eliminar(proyecto.id_proyecto):
                self.view.mostrar_mensaje("Proyecto eliminado exitosamente.")
            else:
                self.view.mostrar_mensaje("Error al eliminar en la base de datos.")
        else:
            self.view.mostrar_mensaje("Operación cancelada.")
