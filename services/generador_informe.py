from models.empleado import Empleado
from services.exportador import Exportador


class GeneradorInforme:
    """Arma el informe de empleados usando el dominio y lo delega a un Exportador."""

    COLUMNAS = ["ID", "Nombre", "Cargo", "Departamento", "Correo", "Horas totales", "Bono estimado"]

    def __init__(self, exportador: Exportador):
        self.exportador = exportador

    def generar(self, empleados: list[Empleado], horas_por_empleado: dict[int, float], ruta: str) -> str:
        filas = []
        for e in empleados:
            d = e.datos_publicos()
            filas.append([
                d["id"], d["nombre"], d["cargo"], d["departamento"], d["correo"],
                f"{horas_por_empleado.get(e.id_empleado, 0):.2f}",
                f"{e.calcular_bono():,.0f}",
            ])
        return self.exportador.exportar("Informe de empleados", self.COLUMNAS, filas, ruta)
