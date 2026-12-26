"""Utilidades visuales exclusivas de la terminal."""

import os
import shutil
import subprocess
import sys

import pyfiglet
from colorama import Fore


def limpiar_terminal() -> None:
    """Limpia una terminal interactiva cuando el entorno lo permite.

    Windows conserva cls. En Unix se utiliza clear si esta disponible y TERM
    no esta vacio ni es dumb. Una salida redirigida o ausente no se limpia.
    Los fallos del sistema al limpiar se omiten; otros errores se propagan.

    Ejemplo: limpiar_terminal().
    """
    try:
        if sys.stdout is None or not sys.stdout.isatty():
            return
        if os.name == 'nt':
            os.system('cls')
            return
        if os.name != 'posix':
            return
        if os.environ.get('TERM', '').strip().lower() in ('', 'dumb'):
            return
        comando = shutil.which('clear')
        if comando is not None:
            subprocess.run([comando], check=False, stderr=subprocess.DEVNULL)
    except OSError:
        # La limpieza es visual; no debe impedir el uso del menu.
        return


def big_text(texto:str, color='WHITE'):
    """Convierte un texto en letras grandes adaptadas a la terminal."""
    try:
        ancho_terminal = _obtener_ancho_ajustado()
        texto_grande = pyfiglet.figlet_format(
            str(texto),
            font='small',
            width=ancho_terminal
        )

        # ■ WHITE MANTIENE EL COLOR POR DEFECTO DE LA ANTIGUA FUNCIÓN.
        color_terminal = Fore.WHITE if color == 'WHITE' else color
        if color_terminal:
            return f'{color_terminal}{texto_grande}{Fore.RESET}'
        return texto_grande
    except Exception:
        return ''


def obtener_tamaño_terminal():
    """Devuelve las columnas y filas disponibles en la terminal."""
    return shutil.get_terminal_size()


def imprimir_con_pausa(texto:str, lineas_por_pausa:int=None):
    """Imprime un texto por bloques y espera entre cada bloque."""
    _, filas_terminal = obtener_tamaño_terminal()
    lineas = texto.split('\n')
    total_por_bloque = lineas_por_pausa or max(1, filas_terminal - 1)

    for numero_linea, linea in enumerate(lineas, 1):
        print(linea)

        if numero_linea % total_por_bloque == 0 and numero_linea < len(lineas):
            input("\n--- Presiona Enter para continuar ---\n")


def _obtener_ancho_ajustado(margen:int=10):
    """Calcula un ancho legible dejando un margen de seguridad."""
    columnas, _ = obtener_tamaño_terminal()
    return max(20, columnas - margen)


