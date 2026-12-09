from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from services.validador_entradas import ValidadorEntradas

if TYPE_CHECKING:
    from models.empleado import Empleado
    from models.proyecto import Proyecto


class Asignacion:
    """Relación Empleado - Proyecto, con fecha y rol."""

    def __init__(self, empleado: Empleado, proyecto: Proyecto, rol: str,
                 fecha_asignacion: date | None = None, id_asignacion: int | None = None):
        self.id_asignacion = id_asignacion
        self.empleado = empleado
        self.proyecto = proyecto
        self.fecha_asignacion = fecha_asignacion or date.today()
        self.rol = rol

    @property
    def rol(self) -> str:
        return self._rol

    @rol.setter
    def rol(self, valor: str) -> None:
        limpio = ValidadorEntradas.sanitizar(valor, 60)
        if len(limpio) < 3:
            raise ValueError("El rol debe tener al menos 3 caracteres.")
        self._rol = limpio

    def __str__(self) -> str:
        return (f"Asignación | {self.empleado.nombre} -> {self.proyecto.nombre} "
                f"| Rol: {self.rol} | Desde: {self.fecha_asignacion:%d-%m-%Y}")
