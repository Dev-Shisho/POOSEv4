from services.exportador import Exportador


class ExportadorExcel(Exportador):
    @staticmethod
    def _celda_segura(valor):
        # Evita inyección de fórmulas al abrir el archivo en Excel.
        if isinstance(valor, str) and valor[:1] in ("=", "+", "-", "@"):
            return "'" + valor
        return valor

    def exportar(self, titulo: str, columnas: list[str], filas: list[list], ruta: str) -> str:
        try:
            from openpyxl import Workbook
        except ImportError:
            raise RuntimeError("Falta instalar openpyxl: pip install openpyxl")

        libro = Workbook()
        hoja = libro.active
        hoja.title = titulo[:31]
        hoja.append(columnas)
        for fila in filas:
            hoja.append([self._celda_segura(celda) for celda in fila])
        libro.save(ruta)
        return ruta
