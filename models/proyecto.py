from __future__ import annotations

from datetime import date

from models.asignacion import Asignacion
from services.validador_entradas import ValidadorEntradas


class Proyecto:
    """Modelo (DTO) para la entidad Proyecto."""

    def __init__(self, nombre: str, descripcion: str, fecha_inicio: date | None = None,
                 id_proyecto: int | None = None):
        self.id_proyecto = id_proyecto
        self.nombre = nombre
        self.descripcion = descripcion
        self.fecha_inicio = fecha_inicio or date.today()
        self.asignaciones: list[Asignacion] = []

    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        limpio = ValidadorEntradas.sanitizar(valor, 100)
        if len(limpio) < 3:
            raise ValueError("El nombre del proyecto debe tener al menos 3 caracteres.")
        self._nombre = limpio

    @property
    def descripcion(self) -> str:
        return self._descripcion

    @descripcion.setter
    def descripcion(self, valor: str) -> None:
        self._descripcion = ValidadorEntradas.sanitizar(valor, 400)

    def asignar(self, empleado, rol: str) -> Asignacion:
        if any(a.empleado.id_empleado == empleado.id_empleado for a in self.asignaciones):
            raise ValueError("El empleado ya está asignado a este proyecto.")
        asignacion = Asignacion(empleado, self, rol)
        self.asignaciones.append(asignacion)
        empleado.asignaciones.append(asignacion)
        return asignacion

    def __str__(self) -> str:
        id_str = self.id_proyecto if self.id_proyecto is not None else 'Sin asignar'
        return f"Proyecto [ID: {id_str}] | {self.nombre} | Inicio: {self.fecha_inicio:%d-%m-%Y} | {self.descripcion}"
