from services.exportador import Exportador


class ExportadorPDF(Exportador):
    def exportar(self, titulo: str, columnas: list[str], filas: list[list], ruta: str) -> str:
        try:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import A4, landscape
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
        except ImportError:
            raise RuntimeError("Falta instalar reportlab: pip install reportlab")

        doc = SimpleDocTemplate(ruta, pagesize=landscape(A4))
        estilos = getSampleStyleSheet()
        datos = [columnas] + [[str(celda) for celda in fila] for fila in filas]
        tabla = Table(datos, repeatRows=1)
        tabla.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#3b3486")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
        ]))
        doc.build([Paragraph(titulo, estilos["Title"]), Spacer(1, 12), tabla])
        return ruta
