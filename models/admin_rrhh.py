from models.departamento import Departamento
from models.empleado import Empleado


class AdminRRHH(Empleado):
    """Empleado de Recursos Humanos: registra empleados y los asigna a departamentos."""
    TIPO = "ADMIN_RRHH"
    CARGO = "Administrador RRHH"

    def calcular_bono(self) -> float:
        # 8% fijo del salario
        return self.salario * 0.08

    def registrar_empleado(self, empleado: Empleado, departamento: Departamento | None = None) -> Empleado:
        if not isinstance(empleado, Empleado):
            raise TypeError("Solo se pueden registrar empleados.")
        if departamento is not None:
            self.asignar_a_depto(empleado, departamento)
        return empleado

    def asignar_a_depto(self, empleado: Empleado, departamento: Departamento) -> None:
        if empleado.departamento is not None:
            raise ValueError("El empleado ya tiene departamento. Use reasignar.")
        departamento.agregar(empleado)

    def reasignar(self, empleado: Empleado, nuevo_departamento: Departamento) -> None:
        actual = empleado.departamento
        if actual is not None and actual.id_departamento == nuevo_departamento.id_departamento:
            raise ValueError("El empleado ya pertenece a ese departamento.")
        if actual is not None:
            actual.quitar(empleado)
        nuevo_departamento.agregar(empleado)
