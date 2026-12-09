from views.utils import leer_decimal, leer_numero


class ServiciosExternosView:
    @staticmethod
    def mostrar_menu(nombre):
        print("\n" + "-"*40)
        print(" SERVICIOS EXTERNOS - " + nombre)
        print("-"*40)
        print("1.- Consultar clima de una ciudad")
        print("2.- Convertir pago a moneda extranjera")
        print("3.- Ver historial de consultas")
        print("0.- Volver al menú principal")
        print("-"*40)
        return leer_numero("Seleccione una opción: ")

    @staticmethod
    def solicitar_ciudad():
        return input("Ciudad del proyecto (ej: Santiago): ")

    @staticmethod
    def solicitar_conversion():
        monto = leer_decimal("Monto del pago en pesos chilenos: ")
        moneda = input("Moneda de destino (ej: USD, EUR, PEN): ")
        return monto, moneda

    @staticmethod
    def mostrar_clima(clima):
        print("\n--- Clima en", clima["ciudad"] + ",", clima["pais"], "---")
        print("Estado:", clima["estado"])
        print("Temperatura:", clima["temperatura"], "°C")
        print("Humedad:", clima["humedad"], "%")
        print("Sugerencia:", clima["recomendacion"])

    @staticmethod
    def mostrar_conversion(pago):
        print("\n--- Pago en moneda extranjera ---")
        print("Monto:", pago["monto_clp"], "pesos chilenos")
        print("Pago:", pago["monto_convertido"], pago["moneda"])

    @staticmethod
    def mostrar_historial(consultas):
        print("\n--- Historial de consultas ---")
        if len(consultas) == 0:
            print("Todavía no hay consultas guardadas.")
        for c in consultas:
            print(c["fecha"], "|", c["usuario"], "|", c["tipo"], "|", c["resultado"])

    @staticmethod
    def mostrar_mensaje(mensaje):
        print("[SERVICIOS]", mensaje)
