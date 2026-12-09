import json
import math
from datetime import datetime

import requests

from services.validador_entradas import ValidadorEntradas

# APIs que se usan en el sistema (son gratis y no piden llave)
URL_CIUDAD = "https://geocoding-api.open-meteo.com/v1/search"
URL_CLIMA = "https://api.open-meteo.com/v1/forecast"
URL_CAMBIO = "https://open.er-api.com/v6/latest/CLP"

ARCHIVO_HISTORIAL = "historial_consultas.json"


class ErrorServicio(Exception):
    # error propio para cuando falla una API
    pass


def obtener_json(url, parametros=None):
    # hace la consulta a la API y devuelve el json como diccionario
    try:
        respuesta = requests.get(url, params=parametros, timeout=10)
    except requests.exceptions.Timeout:
        raise ErrorServicio("El servicio se demoró mucho en responder.")
    except requests.exceptions.ConnectionError:
        raise ErrorServicio("No hay conexión con el servicio. Revise su internet.")
    except requests.exceptions.RequestException:
        raise ErrorServicio("No se pudo hacer la consulta.")

    # revisar el codigo de respuesta
    if respuesta.status_code == 404:
        raise ErrorServicio("El servicio no encontró lo que se pidió (error 404).")
    elif respuesta.status_code >= 500:
        raise ErrorServicio("El servicio externo tiene problemas (error " + str(respuesta.status_code) + ").")
    elif respuesta.status_code != 200:
        raise ErrorServicio("El servicio rechazó la consulta (código " + str(respuesta.status_code) + ").")

    try:
        datos = respuesta.json()
    except ValueError:
        raise ErrorServicio("La respuesta del servicio no se pudo leer.")
    return datos


def describir_estado(codigo):
    # la API manda el estado del tiempo como un numero, aca se pasa a texto
    if codigo == 0:
        return "Despejado"
    elif codigo <= 3:
        return "Nublado"
    elif codigo <= 48:
        return "Niebla"
    elif codigo <= 67:
        return "Lluvia"
    elif codigo <= 77:
        return "Nieve"
    elif codigo <= 82:
        return "Chubascos"
    else:
        return "Tormenta"


def consultar_clima(ciudad):
    if not ValidadorEntradas.validar("ciudad", ciudad):
        raise ValueError("Ciudad inválida: use solo letras y espacios.")
    ciudad = ciudad.strip()

    # primero se buscan las coordenadas de la ciudad
    datos = obtener_json(URL_CIUDAD, {"name": ciudad, "count": 1, "language": "es"})
    # si no hay resultados la API no manda "results" o lo manda vacío
    if not isinstance(datos, dict) or not datos.get("results"):
        raise ErrorServicio("No se encontró esa ciudad.")
    lugar = datos["results"][0]

    # despues se pide el clima con esas coordenadas
    try:
        parametros = {
            "latitude": float(lugar["latitude"]),
            "longitude": float(lugar["longitude"]),
            "current": "temperature_2m,relative_humidity_2m,weather_code",
        }
    except (KeyError, TypeError, ValueError):
        raise ErrorServicio("El servicio de ubicación mandó datos incompletos.")
    datos = obtener_json(URL_CLIMA, parametros)

    try:
        actual = datos["current"]
        codigo = actual["weather_code"]
        clima = {
            "ciudad": lugar["name"],
            "pais": lugar.get("country", "-"),
            "temperatura": actual["temperature_2m"],
            "humedad": actual["relative_humidity_2m"],
            "estado": describir_estado(codigo),
        }
    except (KeyError, TypeError):
        raise ErrorServicio("El servicio de clima mandó datos incompletos.")

    # desde el codigo 51 hacia arriba es lluvia, nieve o tormenta
    if codigo >= 51:
        clima["recomendacion"] = "Hay lluvia o nieve, conviene reprogramar el trabajo en terreno."
    else:
        clima["recomendacion"] = "Buen tiempo para trabajar en terreno."
    return clima


def convertir_pago(monto_clp, moneda):
    # isfinite evita "nan" o "inf", que float() acepta como números
    if not math.isfinite(monto_clp) or monto_clp <= 0:
        raise ValueError("El monto debe ser un número mayor a 0.")
    if not ValidadorEntradas.validar("moneda", moneda):
        raise ValueError("Moneda inválida: use un código de 3 letras (ej: USD, EUR, PEN).")
    moneda = moneda.strip().upper()

    datos = obtener_json(URL_CAMBIO)
    # esta API responde 200 incluso cuando falla, por eso se revisa "result"
    if not isinstance(datos, dict) or datos.get("result") != "success" or "rates" not in datos:
        raise ErrorServicio("El servicio de tipo de cambio no mandó datos.")
    tasas = datos["rates"]
    if moneda not in tasas:
        raise ValueError("La moneda " + moneda + " no existe en el servicio.")

    # la tasa es cuanto vale 1 peso chileno en la otra moneda
    tasa = tasas[moneda]
    convertido = round(monto_clp * tasa, 2)

    pago = {
        "monto_clp": monto_clp,
        "moneda": moneda,
        "tasa": tasa,
        "monto_convertido": convertido,
    }
    return pago


# ---- historial: las consultas se guardan en un archivo json ----

def leer_historial():
    try:
        archivo = open(ARCHIVO_HISTORIAL, "r", encoding="utf-8")
        consultas = json.load(archivo)
        archivo.close()
        return consultas
    except (FileNotFoundError, json.JSONDecodeError):
        # si el archivo no existe todavia se devuelve una lista vacia
        return []


def guardar_historial(usuario, tipo, resultado):
    consultas = leer_historial()
    nueva = {
        "fecha": datetime.now().strftime("%d-%m-%Y %H:%M"),
        "usuario": usuario,
        "tipo": tipo,
        "resultado": resultado,
    }
    consultas.append(nueva)
    try:
        archivo = open(ARCHIVO_HISTORIAL, "w", encoding="utf-8")
        json.dump(consultas, archivo, ensure_ascii=False, indent=2)
        archivo.close()
    except OSError:
        print("Aviso: no se pudo guardar la consulta en el historial.")
