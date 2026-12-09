from abc import ABC, abstractmethod


class Exportador(ABC):
    """Interfaz para exportar tablas de datos a distintos formatos."""

    @abstractmethod
    def exportar(self, titulo: str, columnas: list[str], filas: list[list], ruta: str) -> str:
        """Escribe el archivo en 'ruta' y retorna la ruta final."""
        ...
