from datetime import date

from models.departamento import Departamento
from models.empleado import Empleado


class Gerente(Empleado):
    """Empleado que dirige un departamento y aprueba asignaciones a proyectos."""
    TIPO = "GERENTE"
    CARGO = "Gerente"

    def __init__(self, nombre: str, direccion: str, telefono: str, correo: str,
                 fecha_inicio_contrato: date, salario: float,
                 nivel: int = 1, departamento_dirigido: Departamento | None = None, **kwargs):
        super().__init__(nombre, direccion, telefono, correo, fecha_inicio_contrato, salario, **kwargs)
        self.nivel = nivel
        self.departamento_dirigido = departamento_dirigido

    @property
    def nivel(self) -> int:
        return self._nivel

    @nivel.setter
    def nivel(self, valor: int) -> None:
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise TypeError("El nivel debe ser un número entero.")
        if not 1 <= valor <= 5:
            raise ValueError("El nivel debe estar entre 1 y 5.")
        self._nivel = valor

    @property
    def departamento_dirigido(self) -> Departamento | None:
        return self._departamento_dirigido

    @departamento_dirigido.setter
    def departamento_dirigido(self, valor: Departamento | None) -> None:
        if valor is not None and not isinstance(valor, Departamento):
            raise TypeError("El departamento dirigido debe ser una instancia de Departamento o None.")
        self._departamento_dirigido = valor
        if valor is not None:
            valor.gerente = self

    def calcular_bono(self) -> float:
        # 5% del salario por cada nivel de gerencia
        return self.salario * 0.05 * self.nivel

    def aprobar_asignacion(self, asignacion) -> bool:
        """Solo puede aprobar asignaciones de empleados del departamento que dirige."""
        if self.departamento_dirigido is None:
            raise PermissionError("Usted no dirige ningún departamento.")
        depto_empleado = asignacion.empleado.departamento
        if depto_empleado is None or depto_empleado.id_departamento != self.departamento_dirigido.id_departamento:
            raise PermissionError("El empleado no pertenece al departamento que usted dirige.")
        return True
