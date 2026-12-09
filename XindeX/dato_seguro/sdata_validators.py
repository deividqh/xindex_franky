"""Conversores y validadores puros usados por Sdata."""

import ast
import ipaddress
import re
from datetime import date, datetime, time


LETRAS_DNI = 'TRWAGMYFPDXBNJZSQVHLCKE'


def identidad(valor):
    """Devuelve el valor sin transformarlo."""
    return valor


def convertir_entero(valor):
    """Convierte un entero escrito sin decimales."""
    if isinstance(valor, bool):
        return None
    if isinstance(valor, int):
        return valor
    if not re.fullmatch(r'-?\d+', str(valor)):
        return None
    return int(valor)


def convertir_decimal(valor):
    """Convierte un número decimal escrito con punto."""
    if isinstance(valor, bool):
        return None
    if isinstance(valor, (int, float)):
        return float(valor)
    if not re.fullmatch(r'[+-]?(?:\d*\.\d+|\d+\.\d*|\d+)', str(valor)):
        return None
    return float(valor)


def convertir_fecha(valor, formato='%d/%m/%Y'):
    """Convierte un texto en una fecha."""
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    try:
        return datetime.strptime(str(valor), formato).date()
    except (TypeError, ValueError):
        return None


def convertir_hora(valor, formato='%H:%M'):
    """Convierte un texto en una hora."""
    if isinstance(valor, time):
        return valor
    try:
        return datetime.strptime(str(valor), formato).time()
    except (TypeError, ValueError):
        return None


def partir_dni(valor):
    """Separa el número y la letra de un DNI con formato correcto."""
    if not isinstance(valor, str):
        return None, None
    coincidencia = re.fullmatch(r'(\d{8})[-.\s]?([A-Za-z])', valor.strip())
    if not coincidencia:
        return None, None
    return coincidencia.group(1), coincidencia.group(2).upper()


def validar_dni(valor):
    """Comprueba el formato y la letra de control de un DNI."""
    numero, letra = partir_dni(valor)
    if numero is None:
        return False
    return LETRAS_DNI[int(numero) % 23] == letra


def convertir_dni(valor):
    """Devuelve un DNI válido en formato compacto y con letra mayúscula."""
    if not validar_dni(valor):
        return None
    numero, letra = partir_dni(valor)
    return f'{numero}{letra}'


def partir_email(valor):
    """Separa la parte local y el dominio de un correo razonable."""
    if not isinstance(valor, str):
        return None
    patron = r'([A-Za-z0-9._%+-]+)@([A-Za-z0-9.-]+)'
    coincidencia = re.fullmatch(patron, valor.strip())
    if not coincidencia:
        return None
    return coincidencia.group(1), coincidencia.group(2)


def convertir_email(valor):
    """Devuelve el correo limpio si su estructura es válida."""
    if partir_email(valor) is None:
        return None
    return valor.strip()


def convertir_ipv4(valor):
    """Devuelve una dirección IPv4 canónica o None."""
    try:
        return str(ipaddress.IPv4Address(str(valor).strip()))
    except (ipaddress.AddressValueError, ValueError):
        return None


def partir_ipv4(valor):
    """Separa una IPv4 válida en sus cuatro grupos."""
    ip = convertir_ipv4(valor)
    return tuple(ip.split('.')) if ip else None


def separar_lista(cadena, separador=','):
    """Separa una cadena y limpia los espacios de cada elemento."""
    if not isinstance(cadena, str):
        return None
    cadena = cadena.strip().strip(separador)
    if not cadena:
        return None
    return [elemento.strip() for elemento in cadena.split(separador)]


def convertir_matriz(valor):
    """Convierte un texto y valida que contenga una lista de listas."""
    if isinstance(valor, str):
        try:
            # ■ LITERAL_EVAL LEE LA ESTRUCTURA SIN EJECUTAR EL TEXTO RECIBIDO.
            valor = ast.literal_eval(valor)
        except (SyntaxError, ValueError):
            return None

    # ■ LA MATRIZ PUEDE ESTAR VACÍA, SER IRREGULAR Y CONTENER VALORES MIXTOS.
    if not isinstance(valor, list):
        return None
    if not all(isinstance(fila, list) for fila in valor):
        return None
    return valor


def validar_frase(texto):
    """Admite letras, números, espacios y separadores sencillos."""
    if not isinstance(texto, str):
        return False
    texto = texto.strip()
    if not texto:
        return None
    return re.fullmatch(r'[A-Za-z0-9\s._-]+', texto) is not None


def validar_caracter(texto):
    """Comprueba que se haya recibido un único carácter imprimible."""
    return isinstance(texto, str) and len(texto) == 1 and texto.isprintable()


def validar_texto(texto):
    """Comprueba que todos los caracteres recibidos sean imprimibles."""
    return isinstance(texto, str) and bool(texto) and texto.isprintable()


def validar_caracter_palabra(texto):
    """Comprueba que sea una sola letra, dígito o guion bajo."""
    return isinstance(texto, str) and re.fullmatch(r'\w', texto) is not None


def formatear_fecha(valor, formato_entrada='%d/%m/%Y', formato_salida='%d/%m/%Y'):
    """Valida una fecha y la devuelve con el formato solicitado."""
    fecha = convertir_fecha(valor, formato_entrada)
    return fecha.strftime(formato_salida) if fecha else False


def formatear_hora(valor, formato_entrada='%H:%M:%S', formato_salida='%H:%M:%S'):
    """Valida una hora y la devuelve con el formato solicitado."""
    hora = convertir_hora(valor, formato_entrada)
    return hora.strftime(formato_salida) if hora else False


