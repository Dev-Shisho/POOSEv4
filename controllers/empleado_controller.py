from models.admin_rrhh import AdminRRHH
from models.asignacion_dao import AsignacionDAO
from models.departamento_dao import DepartamentoDAO
from models.empleado import Empleado
from models.empleado_dao import EmpleadoDAO
from models.gerente import Gerente
from models.proyecto_dao import ProyectoDAO
from models.registro_tiempo_dao import RegistroTiempoDAO
from models.usuario import Usuario
from services.exportador_excel import ExportadorExcel
from services.exportador_pdf import ExportadorPDF
from services.generador_informe import GeneradorInforme
from services.validador_entradas import ValidadorEntradas
from views.empleado_view import EmpleadoView

ERRORES_DOMINIO = (ValueError, TypeError, PermissionError)


class EmpleadoController:
    """Módulo de Recursos Humanos. Las opciones dependen del cargo del usuario que inició sesión."""

    def __init__(self):
        self.view = EmpleadoView()
        self.actual: Empleado | None = None

    # ---------- flujo principal ----------
    def ejecutar(self) -> None:
        if self.actual is None and not self.iniciar_sesion():
            return
        while True:
            opcion = self.view.mostrar_menu(self.actual)
            if opcion == 1:
                self.registrar_horas()
            elif opcion == 2:
                self.ver_perfil()
            elif opcion == 3:
                self.actualizar_contacto()
            elif opcion == 4:
                self.view.mostrar_lista_empleados(EmpleadoDAO.obtener_todos())
            elif opcion == 5:
                self.generar_informe()
            elif opcion == 6:
                self.agregar_empleado()
            elif opcion == 7:
                self.asignar_departamento(reasignar=False)
            elif opcion == 8:
                self.asignar_departamento(reasignar=True)
            elif opcion == 9:
                self.eliminar_empleado()
            elif opcion == 10:
                self.aprobar_asignacion()
            elif opcion == 0:
                self.view.mostrar_mensaje("Volviendo al menú principal.")
                break
            else:
                self.view.mostrar_mensaje("Opción no válida.")

    def iniciar_sesion(self) -> bool:
        """Pide usuario y contraseña (máximo 3 intentos). Deja al empleado en self.actual."""
        if EmpleadoDAO.contar() == 0:
            self.view.mostrar_mensaje("No hay empleados registrados. Cree el primer Administrador RRHH.")
            if not self._crear_primer_admin():
                return False
        for _ in range(3):
            username, password = self.view.formulario_login()
            if not username or not password:
                self.view.mostrar_mensaje("El usuario y la contraseña no pueden estar vacíos.")
                continue
            # Formato inválido o contraseña demasiado larga: ni siquiera se consulta la BD.
            # Se muestra el mismo mensaje para no revelar qué usuarios existen.
            if not ValidadorEntradas.validar("username", username) or len(password) > 128:
                self.view.mostrar_mensaje("Credenciales incorrectas.")
                continue
            empleado = EmpleadoDAO.obtener_por_username(username)
            if empleado and empleado.usuario and empleado.usuario.autenticar(password):
                self.actual = empleado
                self.view.mostrar_mensaje(f"Bienvenido/a, {empleado.nombre}.")
                return True
            self.view.mostrar_mensaje("Credenciales incorrectas.")
        self.view.mostrar_mensaje("Demasiados intentos fallidos.")
        return False

    def _crear_primer_admin(self) -> bool:
        datos = self.view.formulario_nuevo_empleado([], solo_admin=True)
        try:
            admin = self._construir_empleado(datos)
        except ERRORES_DOMINIO as e:
            self.view.mostrar_mensaje(f"Error en los datos ingresados: {e}")
            return False
        if EmpleadoDAO.crear(admin):
            self.view.mostrar_mensaje("Administrador creado exitosamente.")
            return True
        self.view.mostrar_mensaje("Error al guardar en la base de datos.")
        return False

    def _exigir_admin(self) -> bool:
        if not isinstance(self.actual, AdminRRHH):
            self.view.mostrar_mensaje("No tiene permisos para esta operación.")
            return False
        return True

    @staticmethod
    def _construir_empleado(datos: dict) -> Empleado:
        usuario = Usuario(datos["username"], datos["password"])
        comunes = dict(
            nombre=datos["nombre"], direccion=datos["direccion"], telefono=datos["telefono"],
            correo=datos["correo"], fecha_inicio_contrato=datos["fecha_inicio_contrato"],
            salario=datos["salario"], usuario=usuario,
        )
        if datos["tipo"] == 1:
            gerente = Gerente(nivel=datos["nivel"], **comunes)
            if datos["id_depto_dirigido"]:
                dirigido = DepartamentoDAO.obtener_por_id(datos["id_depto_dirigido"])
                if dirigido is None:
                    raise ValueError("El departamento que dirige no existe.")
                gerente.departamento_dirigido = dirigido
            return gerente
        if datos["tipo"] == 2:
            return AdminRRHH(**comunes)
        raise ValueError("Cargo no válido.")

    # ---------- opciones para todos ----------
    def registrar_horas(self) -> None:
        proyectos = ProyectoDAO.obtener_todos()
        if not proyectos:
            self.view.mostrar_mensaje("No hay proyectos registrados.")
            return
        datos = self.view.formulario_horas(proyectos)
        proyecto = ProyectoDAO.obtener_por_id(datos["id_proyecto"])
        if not proyecto:
            self.view.mostrar_mensaje("Proyecto no encontrado.")
            return
        if not AsignacionDAO.existe(self.actual.id_empleado, proyecto.id_proyecto):
            self.view.mostrar_mensaje("Usted no está asignado a ese proyecto.")
            return
        try:
            registro = self.actual.registrar_horas(proyecto, datos["fecha"], datos["horas"], datos["descripcion"])
            if RegistroTiempoDAO.crear(registro):
                self.view.mostrar_mensaje("Horas registradas exitosamente.")
            else:
                self.view.mostrar_mensaje("Error al guardar en la base de datos.")
        except ERRORES_DOMINIO as e:
            self.view.mostrar_mensaje(f"Error en los datos ingresados: {e}")

    def ver_perfil(self) -> None:
        horas = RegistroTiempoDAO.total_horas(self.actual.id_empleado)
        self.view.mostrar_perfil(self.actual, self.actual.calcular_bono(), horas)

    def actualizar_contacto(self) -> None:
        datos = self.view.formulario_contacto(self.actual)
        try:
            self.actual.actualizar_contacto(datos["direccion"], datos["telefono"], datos["correo"])
            if EmpleadoDAO.actualizar(self.actual):
                self.view.mostrar_mensaje("Datos de contacto actualizados.")
            else:
                self.view.mostrar_mensaje("Error al actualizar en la base de datos.")
        except ERRORES_DOMINIO as e:
            self.view.mostrar_mensaje(f"Error en los datos modificados: {e}")

    def generar_informe(self) -> None:
        opcion = self.view.solicitar_formato_informe()
        if opcion == 1:
            exportador, ruta = ExportadorPDF(), "informe_empleados.pdf"
        elif opcion == 2:
            exportador, ruta = ExportadorExcel(), "informe_empleados.xlsx"
        else:
            self.view.mostrar_mensaje("Operación cancelada.")
            return
        empleados = EmpleadoDAO.obtener_todos()
        horas = {e.id_empleado: RegistroTiempoDAO.total_horas(e.id_empleado) for e in empleados}
        try:
            GeneradorInforme(exportador).generar(empleados, horas, ruta)
            self.view.mostrar_mensaje(f"Informe generado: {ruta}")
        except (RuntimeError, OSError) as e:
            self.view.mostrar_mensaje(f"No se pudo generar el informe: {e}")

    # ---------- solo AdminRRHH ----------
    def agregar_empleado(self) -> None:
        if not self._exigir_admin():
            return
        datos = self.view.formulario_nuevo_empleado(DepartamentoDAO.obtener_todos())
        try:
            nuevo = self._construir_empleado(datos)
            if EmpleadoDAO.obtener_por_username(datos["username"]):
                self.view.mostrar_mensaje("Error: ya existe un usuario con ese nombre.")
                return
            departamento = None
            if datos["id_departamento"]:
                departamento = DepartamentoDAO.obtener_por_id(datos["id_departamento"])
                if departamento is None:
                    self.view.mostrar_mensaje("El departamento indicado no existe.")
                    return
            self.actual.registrar_empleado(nuevo, departamento)
            if EmpleadoDAO.crear(nuevo):
                self.view.mostrar_mensaje(f"Empleado registrado exitosamente con ID {nuevo.id_empleado}.")
            else:
                self.view.mostrar_mensaje("Error al guardar en la base de datos.")
        except ERRORES_DOMINIO as e:
            self.view.mostrar_mensaje(f"Error en los datos ingresados: {e}")

    def asignar_departamento(self, reasignar: bool) -> None:
        if not self._exigir_admin():
            return
        empleado = EmpleadoDAO.obtener_por_id(self.view.solicitar_id_empleado())
        if not empleado:
            self.view.mostrar_mensaje("Empleado no encontrado.")
            return
        departamentos = DepartamentoDAO.obtener_todos()
        departamento = DepartamentoDAO.obtener_por_id(self.view.solicitar_id_departamento(departamentos))
        if not departamento:
            self.view.mostrar_mensaje("Departamento no encontrado.")
            return
        try:
            if reasignar:
                self.actual.reasignar(empleado, departamento)
            else:
                self.actual.asignar_a_depto(empleado, departamento)
            if EmpleadoDAO.actualizar(empleado):
                self.view.mostrar_mensaje(f"{empleado.nombre} ahora pertenece a {departamento.nombre}.")
            else:
                self.view.mostrar_mensaje("Error al actualizar en la base de datos.")
        except ERRORES_DOMINIO as e:
            self.view.mostrar_mensaje(f"No se pudo completar la operación: {e}")

    def eliminar_empleado(self) -> None:
        if not self._exigir_admin():
            return
        empleado = EmpleadoDAO.obtener_por_id(self.view.solicitar_id_empleado())
        if not empleado:
            self.view.mostrar_mensaje("Empleado no encontrado.")
            return
        if empleado.id_empleado == self.actual.id_empleado:
            self.view.mostrar_mensaje("No puede eliminar su propia cuenta.")
            return
        if self.view.confirmar_eliminacion(empleado.nombre):
            if EmpleadoDAO.eliminar(empleado.id_empleado):
                self.view.mostrar_mensaje("Empleado eliminado exitosamente.")
            else:
                self.view.mostrar_mensaje("Error al eliminar en la base de datos.")
        else:
            self.view.mostrar_mensaje("Operación cancelada.")

    # ---------- solo Gerente ----------
    def aprobar_asignacion(self) -> None:
        if not isinstance(self.actual, Gerente):
            self.view.mostrar_mensaje("No tiene permisos para esta operación.")
            return
        datos = self.view.formulario_asignacion(ProyectoDAO.obtener_todos())
        empleado = EmpleadoDAO.obtener_por_id(datos["id_empleado"])
        proyecto = ProyectoDAO.obtener_por_id(datos["id_proyecto"])
        if not empleado or not proyecto:
            self.view.mostrar_mensaje("Empleado o proyecto no encontrado.")
            return
        if AsignacionDAO.existe(empleado.id_empleado, proyecto.id_proyecto):
            self.view.mostrar_mensaje("El empleado ya está asignado a ese proyecto.")
            return
        try:
            asignacion = proyecto.asignar(empleado, datos["rol"])
            self.actual.aprobar_asignacion(asignacion)
            if AsignacionDAO.crear(asignacion):
                self.view.mostrar_mensaje("Asignación aprobada y registrada.")
            else:
                self.view.mostrar_mensaje("Error al guardar en la base de datos.")
        except ERRORES_DOMINIO as e:
            self.view.mostrar_mensaje(f"Asignación rechazada: {e}")
