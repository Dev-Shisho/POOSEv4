class Departamento:
    """
    Modelo (DTO) para la entidad Departamento.
    Atributos:
    - id_departamento (int | None): Identificador único del departamento en BD.
    - nombre (str): Nombre del departamento (e.g. Desarrollo, Operaciones).
    - piso (int): Piso donde se ubica el departamento.
    - empleados (list): Empleados del departamento (agregación, 0..*).
    - gerente: Gerente que dirige el departamento (1).
    """

    def __init__(self, nombre: str, piso: int, id_departamento: int | None = None):
        self.id_departamento = id_departamento
        self.nombre = nombre
        self.piso = piso
        self.empleados: list = []
        self.gerente = None

    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        if not isinstance(valor, str) or len(valor.strip()) < 3:
            raise ValueError("El nombre del departamento debe tener al menos 3 caracteres.")
        self._nombre = valor.strip().title()

    @property
    def piso(self) -> int:
        return self._piso

    @piso.setter
    def piso(self, valor: int) -> None:
        if not isinstance(valor, int):
            raise TypeError("El piso debe ser un número entero.")
        self._piso = valor

    def agregar(self, empleado) -> None:
        """Agrega un empleado al departamento (y actualiza el empleado)."""
        if empleado in self.empleados:
            raise ValueError("El empleado ya pertenece a este departamento.")
        actual = empleado.departamento
        if actual is not None and actual.id_departamento != self.id_departamento:
            raise ValueError("El empleado ya pertenece a otro departamento. Use reasignar.")
        self.empleados.append(empleado)
        empleado.departamento = self

    def quitar(self, empleado) -> None:
        """Quita un empleado del departamento (y deja al empleado sin departamento)."""
        if empleado in self.empleados:
            self.empleados.remove(empleado)
        empleado.departamento = None

    def __str__(self) -> str:
        id_str = self.id_departamento if self.id_departamento is not None else 'Sin asignar'
        return f"Departamento [ID: {id_str}] | Nombre: {self.nombre} | Piso: {self.piso}"

    def __repr__(self) -> str:
        return f"Departamento(id_departamento={self.id_departamento}, nombre='{self.nombre}', piso={self.piso})"
