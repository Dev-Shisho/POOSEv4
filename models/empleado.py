from abc import ABC, abstractmethod
from datetime import date

from models.departamento import Departamento
from models.registro_tiempo import RegistroTiempo
from services.servicio_cifrado import ServicioCifrado
from services.validador_entradas import ValidadorEntradas


class Empleado(ABC):
    """
    Modelo base (abstracto) para los empleados de EcoTech.
    Composición: Usuario (1) y RegistroTiempo (0..*).
    Agregación: pertenece a un Departamento.
    Dependencia: ServicioCifrado (cifra los datos sensibles).
    """
    TIPO: str = ""    # valor que se guarda en BD
    CARGO: str = ""   # nombre para mostrar

    def __init__(self, nombre: str, direccion: str, telefono: str, correo: str,
                 fecha_inicio_contrato: date, salario: float,
                 id_empleado: int | None = None,
                 departamento: Departamento | None = None,
                 usuario=None):
        self.id_empleado = id_empleado
        self.nombre = nombre
        self.direccion = direccion
        self.telefono = telefono
        self.correo = correo
        self.fecha_inicio_contrato = fecha_inicio_contrato
        self.salario = salario
        self.departamento = departamento
        self.usuario = usuario
        self.registros: list[RegistroTiempo] = []
        self.asignaciones: list = []

    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        limpio = ValidadorEntradas.sanitizar(valor, 100)
        if len(limpio) < 3:
            raise ValueError("El nombre debe tener al menos 3 caracteres.")
        self._nombre = limpio.title()

    @property
    def direccion(self) -> str:
        return self._direccion

    @direccion.setter
    def direccion(self, valor: str) -> None:
        limpio = ValidadorEntradas.sanitizar(valor, 150)
        if len(limpio) < 5:
            raise ValueError("La dirección debe tener al menos 5 caracteres.")
        self._direccion = limpio

    @property
    def telefono(self) -> str:
        return self._telefono

    @telefono.setter
    def telefono(self, valor: str) -> None:
        if not ValidadorEntradas.validar("telefono", valor):
            raise ValueError("Teléfono inválido (8 a 15 dígitos, puede iniciar con '+').")
        self._telefono = "".join(c for c in valor if c.isdigit() or c == "+")

    @property
    def correo(self) -> str:
        return self._correo

    @correo.setter
    def correo(self, valor: str) -> None:
        if not ValidadorEntradas.validar("correo", valor):
            raise ValueError("Correo electrónico inválido.")
        self._correo = valor.strip().lower()

    @property
    def fecha_inicio_contrato(self) -> date:
        return self._fecha_inicio_contrato

    @fecha_inicio_contrato.setter
    def fecha_inicio_contrato(self, valor: date) -> None:
        if not isinstance(valor, date):
            raise TypeError("La fecha de inicio de contrato debe ser una fecha.")
        self._fecha_inicio_contrato = valor

    @property
    def salario(self) -> float:
        return self._salario

    @salario.setter
    def salario(self, valor: float) -> None:
        if isinstance(valor, bool) or not isinstance(valor, (int, float)):
            raise TypeError("El salario debe ser un número.")
        if valor <= 0:
            raise ValueError("El salario debe ser mayor a 0.")
        self._salario = float(valor)

    @property
    def departamento(self) -> Departamento | None:
        return self._departamento

    @departamento.setter
    def departamento(self, valor: Departamento | None) -> None:
        if valor is not None and not isinstance(valor, Departamento):
            raise TypeError("El departamento debe ser una instancia de Departamento o None.")
        self._departamento = valor

    # ---------- comportamiento ----------
    def registrar_horas(self, proyecto, fecha: date, horas: float, descripcion: str) -> RegistroTiempo:
        registro = RegistroTiempo(self, proyecto, fecha, horas, descripcion)
        registro.validar()
        self.registros.append(registro)
        return registro

    @abstractmethod
    def calcular_bono(self) -> float:
        """Cada tipo de empleado calcula su bono de forma distinta."""
        ...

    def datos_publicos(self) -> dict:
        """Datos visibles para cualquier usuario (sin salario, dirección ni teléfono)."""
        return {
            "id": self.id_empleado,
            "nombre": self.nombre,
            "cargo": self.CARGO,
            "correo": self.correo,
            "departamento": self.departamento.nombre if self.departamento else "Sin departamento",
        }

    def actualizar_contacto(self, direccion: str, telefono: str, correo: str) -> None:
        """Actualiza los tres datos o ninguno (si alguno es inválido se restaura el anterior)."""
        anteriores = (self.direccion, self.telefono, self.correo)
        try:
            self.direccion = direccion
            self.telefono = telefono
            self.correo = correo
        except (ValueError, TypeError):
            self._direccion, self._telefono, self._correo = anteriores
            raise

    def datos_cifrados(self, servicio: ServicioCifrado) -> dict:
        """Datos sensibles listos para guardar en la BD."""
        return {
            "direccion": servicio.cifrar(self.direccion),
            "telefono": servicio.cifrar(self.telefono),
            "salario": servicio.cifrar(str(self.salario)),
        }

    def __str__(self) -> str:
        d = self.datos_publicos()
        return (f"{d['cargo']} [ID: {d['id']}] | Nombre: {d['nombre']} "
                f"| Correo: {d['correo']} | Departamento: {d['departamento']}")
