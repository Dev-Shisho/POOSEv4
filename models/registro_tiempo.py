from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from services.validador_entradas import ValidadorEntradas

if TYPE_CHECKING:
    from models.empleado import Empleado
    from models.proyecto import Proyecto


class RegistroTiempo:
    """Horas trabajadas por un empleado en un proyecto (composición con Empleado)."""

    def __init__(self, empleado: Empleado, proyecto: Proyecto, fecha: date, horas: float,
                 descripcion: str, id_registro: int | None = None):
        self.id_registro = id_registro
        self.empleado = empleado
        self.proyecto = proyecto
        self.fecha = fecha
        self.horas = horas
        self.descripcion = ValidadorEntradas.sanitizar(descripcion)

    def validar(self) -> bool:
        if not ValidadorEntradas.validar("horas", self.horas):
            raise ValueError("Las horas deben ser mayores a 0 y no superar 24 por registro.")
        if not ValidadorEntradas.validar("fecha_no_futura", self.fecha):
            raise ValueError("La fecha no puede ser futura.")
        if len(self.descripcion) < 3:
            raise ValueError("La descripción debe tener al menos 3 caracteres.")
        if self.proyecto is None or self.proyecto.id_proyecto is None:
            raise ValueError("El proyecto no es válido.")
        return True

    def __str__(self) -> str:
        return f"Registro [{self.fecha:%d-%m-%Y}] {self.horas} h - {self.descripcion}"
