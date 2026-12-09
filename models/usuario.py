import hashlib
import hmac
import os

from services.validador_entradas import ValidadorEntradas


class Usuario:
    """
    Credenciales de acceso de un empleado (composición: no existe sin empleado).
    La contraseña nunca se guarda en claro: se almacena 'salt$hash' (PBKDF2-SHA256).
    """
    ITERACIONES = 200_000

    def __init__(self, username: str, password: str | None = None, password_hash: str | None = None):
        self.username = username
        if password_hash is not None:
            self._password_hash = password_hash
        elif password is not None:
            self.cambiar_password(password)
        else:
            raise ValueError("Debe indicar una contraseña.")

    @property
    def username(self) -> str:
        return self._username

    @username.setter
    def username(self, valor: str) -> None:
        if not ValidadorEntradas.validar("username", valor):
            raise ValueError("El usuario debe tener 4-30 caracteres (letras, números, '.', '_' o '-').")
        self._username = valor.lower()

    @property
    def password_hash(self) -> str:
        return self._password_hash

    def cambiar_password(self, password: str) -> None:
        if not isinstance(password, str) or len(password) < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres.")
        sal = os.urandom(16)
        derivado = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), sal, self.ITERACIONES)
        self._password_hash = f"{sal.hex()}${derivado.hex()}"

    def autenticar(self, password: str) -> bool:
        try:
            sal_hex, hash_hex = self._password_hash.split("$")
            derivado = hashlib.pbkdf2_hmac(
                "sha256", password.encode("utf-8"), bytes.fromhex(sal_hex), self.ITERACIONES
            )
        except (ValueError, AttributeError):
            return False
        return hmac.compare_digest(derivado.hex(), hash_hex)
