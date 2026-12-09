from services import apis
from views.servicios_externos_view import ServiciosExternosView


class ServiciosExternosController:
    # menu de clima y tipo de cambio

    def __init__(self, empleado):
        self.view = ServiciosExternosView()
        self.empleado = empleado

    def ejecutar(self):
        while True:
            opcion = self.view.mostrar_menu(self.empleado.nombre)
            if opcion == 1:
                self.consultar_clima()
            elif opcion == 2:
                self.convertir_pago()
            elif opcion == 3:
                self.view.mostrar_historial(apis.leer_historial())
            elif opcion == 0:
                self.view.mostrar_mensaje("Volviendo al menú principal.")
                break
            else:
                self.view.mostrar_mensaje("Opción no válida.")

    def consultar_clima(self):
        ciudad = self.view.solicitar_ciudad()
        try:
            clima = apis.consultar_clima(ciudad)
            self.view.mostrar_clima(clima)
            apis.guardar_historial(self.empleado.usuario.username, "clima", clima)
        except ValueError as e:
            # el usuario escribio mal la ciudad
            self.view.mostrar_mensaje("Dato inválido: " + str(e))
        except apis.ErrorServicio as e:
            # fallo la API
            self.view.mostrar_mensaje("No se pudo consultar el clima: " + str(e))

    def convertir_pago(self):
        monto, moneda = self.view.solicitar_conversion()
        try:
            pago = apis.convertir_pago(monto, moneda)
            self.view.mostrar_conversion(pago)
            apis.guardar_historial(self.empleado.usuario.username, "cambio", pago)
        except ValueError as e:
            self.view.mostrar_mensaje("Dato inválido: " + str(e))
        except apis.ErrorServicio as e:
            self.view.mostrar_mensaje("No se pudo convertir el pago: " + str(e))
