from datetime import date, datetime
from getpass import getpass


def leer_numero(mensaje: str) -> int:
    while True:
        try:
            return int(input(mensaje))
        except ValueError:
            print("Error: Debe ingresar un número entero válido.")


def leer_decimal(mensaje: str) -> float:
    while True:
        try:
            return float(input(mensaje).strip().replace(",", "."))
        except ValueError:
            print("Error: Debe ingresar un número válido.")


def leer_fecha(mensaje: str) -> date:
    while True:
        try:
            return datetime.strptime(input(f"{mensaje} (DD-MM-AAAA): ").strip(), "%d-%m-%Y").date()
        except ValueError:
            print("Error: Fecha inválida. Use el formato DD-MM-AAAA.")


def leer_password(mensaje: str = "Contraseña: ", repetir: bool = False) -> str:
    """Lee una contraseña sin mostrarla en pantalla."""
    while True:
        clave = getpass(mensaje)
        if not repetir:
            return clave
        if clave == getpass("Repita la contraseña: "):
            return clave
        print("Las contraseñas no coinciden.")


def confirmar(mensaje: str) -> bool:
    while True:
        resp = input(f"{mensaje} (si/no): ").strip().lower()
        if resp in ("si", "no"):
            return resp == "si"
        print("Respuesta no válida. Por favor, ingrese 'si' o 'no'.")
