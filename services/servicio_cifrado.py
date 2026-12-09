import os
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken


class ServicioCifrado:
    """
    Cifrado simétrico (Fernet / AES) para datos sensibles de los empleados.
    La clave se toma de la variable de entorno ECOTECH_CLAVE o del archivo
    'secret.key' (se genera la primera vez). NO subir secret.key a git.
    """
    RUTA_CLAVE = Path("secret.key")
    _fernet: Fernet | None = None

    def __init__(self):
        if ServicioCifrado._fernet is None:
            ServicioCifrado._fernet = Fernet(self._obtener_clave())

    def _obtener_clave(self) -> bytes:
        desde_entorno = os.environ.get("ECOTECH_CLAVE")
        if desde_entorno:
            return desde_entorno.encode()
        if self.RUTA_CLAVE.exists():
            return self.RUTA_CLAVE.read_bytes().strip()
        clave = Fernet.generate_key()
        fd = os.open(self.RUTA_CLAVE, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "wb") as archivo:
            archivo.write(clave)
        return clave

    def cifrar(self, texto: str) -> str:
        if not isinstance(texto, str):
            raise TypeError("Solo se puede cifrar texto.")
        return self._fernet.encrypt(texto.encode("utf-8")).decode("ascii")

    def descifrar(self, token: str) -> str:
        try:
            return self._fernet.decrypt(token.encode("ascii")).decode("utf-8")
        except InvalidToken:
            raise ValueError("No se pudo descifrar: clave incorrecta o dato alterado.")
