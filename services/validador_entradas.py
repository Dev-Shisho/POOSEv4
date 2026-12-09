import re
import unicodedata
from datetime import date


class ValidadorEntradas:
    """Validación y sanitización de lo que ingresa el usuario."""
    _CORREO = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
    _TELEFONO = re.compile(r"^\+?\d{8,15}$")
    _USERNAME = re.compile(r"^[A-Za-z0-9_.-]{4,30}$")
    _CIUDAD = re.compile(r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ .'-]{2,60}$")   # solo letras, espacios, . ' -
    _MONEDA = re.compile(r"^[A-Za-z]{3}$")                        # código de 3 letras (USD, EUR...)

    @staticmethod
    def sanitizar(texto: str, max_largo: int = 200) -> str:
        """Quita caracteres de control, colapsa espacios y limita el largo."""
        if not isinstance(texto, str):
            raise TypeError("Se esperaba un texto.")
        texto = "".join(" " if c.isspace() else c for c in texto)
        texto = "".join(c for c in texto if unicodedata.category(c) != "Cc")
        return " ".join(texto.split())[:max_largo]

    @staticmethod
    def validar(campo: str, valor) -> bool:
        """
        Campos soportados: correo, telefono, username, ciudad, moneda, horas, fecha_no_futura.
        Retorna True/False (no lanza excepción por un dato inválido).
        """
        if campo == "correo":
            return isinstance(valor, str) and bool(ValidadorEntradas._CORREO.match(valor.strip()))
        if campo == "telefono":
            if not isinstance(valor, str):
                return False
            return bool(ValidadorEntradas._TELEFONO.match(re.sub(r"[\s-]", "", valor)))
        if campo == "username":
            return isinstance(valor, str) and bool(ValidadorEntradas._USERNAME.match(valor))
        if campo == "ciudad":
            return isinstance(valor, str) and bool(ValidadorEntradas._CIUDAD.match(valor.strip()))
        if campo == "moneda":
            return isinstance(valor, str) and bool(ValidadorEntradas._MONEDA.match(valor.strip()))
        if campo == "horas":
            return isinstance(valor, (int, float)) and not isinstance(valor, bool) and 0 < valor <= 24
        if campo == "fecha_no_futura":
            return isinstance(valor, date) and valor <= date.today()
        raise ValueError(f"Campo desconocido para validar: {campo}")
