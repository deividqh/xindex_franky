"""Entrada por teclado para Sdata.

Este módulo se ocupa únicamente de hablar con el usuario por consola.
La validación y la transformación de los datos siguen perteneciendo a Sdata.
"""

from colorama import Fore, Style

from .sdata import PETICION_ABORTADA, SIN_VALOR_POR_DEFECTO, Sdata


def pedir_dato(key_dict:str, tipo=str, msg_entrada='Intro... ',
               permite_nulo:bool=False, valores_between=None,
               obligatorio:bool=None,
               valor_por_defecto=SIN_VALOR_POR_DEFECTO):
    """Pide un dato hasta que Sdata lo considere válido."""
    tipo_normalizado = _normalizar_tipo(tipo)
    mensaje = _crear_mensaje(msg_entrada, tipo_normalizado)
    nombre_tipo = _nombre_tipo(tipo_normalizado)
    es_obligatorio = obligatorio if obligatorio is not None else not permite_nulo
    mensaje_nulo = 'NOT NULL' if es_obligatorio else 'NULL'
    gris = Fore.LIGHTBLACK_EX
    reset = Style.RESET_ALL
    color_nulo = Fore.LIGHTYELLOW_EX if es_obligatorio else Fore.LIGHTGREEN_EX
    aviso_cancelar = (
        f'{gris}[ {Fore.LIGHTRED_EX}<<< ABORT{reset}{gris} ]{reset}'
        if es_obligatorio else ''
    )

    while True:
        entrada = input(
            f'{reset}{aviso_cancelar}{gris} - {reset}'
            f'{Style.BRIGHT}{Fore.LIGHTWHITE_EX}{mensaje}{reset}'
            f'{gris}  - ( {reset}{Fore.YELLOW}{nombre_tipo}{reset}'
            f'{gris} - {reset}{color_nulo}{mensaje_nulo}{reset}'
            f'{gris} ) ____ {reset}'
        )

        if es_obligatorio and entrada.strip() == '<<<':
            print('Petición cancelada.')
            return PETICION_ABORTADA

        # ■ BETWEEN PUEDE RECIBIR LAS OPCIONES APARTE O DENTRO DEL MENSAJE.
        opciones = valores_between
        if tipo_normalizado == 'BETWEEN' and opciones is None:
            opciones = msg_entrada

        resultado = Sdata.validar_dato(
            valor=entrada,
            tipo=tipo_normalizado,
            permite_nulo=permite_nulo,
            valores_between=opciones,
            obligatorio=obligatorio,
            valor_por_defecto=valor_por_defecto
        )

        if resultado.valido:
            return resultado.valor

        print(f'ERROR: {resultado.error}')


def _normalizar_tipo(tipo):
    """Normaliza los nombres especiales usados por la consola."""
    return tipo.strip().upper() if isinstance(tipo, str) else tipo


def _nombre_tipo(tipo):
    """Devuelve el nombre que se muestra en el mensaje de entrada."""
    return tipo.__name__.upper() if isinstance(tipo, type) else str(tipo)


def _crear_mensaje(msg_entrada, tipo):
    """Prepara el texto visible sin intervenir en la validación."""
    if tipo == 'BETWEEN':
        return f'ELIGE ENTRE: {msg_entrada} '
    return msg_entrada


